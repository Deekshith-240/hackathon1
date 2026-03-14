import React, { useEffect, useState } from 'react';

const sampleVitals = [
  { date: '12 Mar', heartRate: '78 bpm', bloodPressure: '120/80', oxygen: '98%', temperature: '36.5 C' },
  { date: '11 Mar', heartRate: '82 bpm', bloodPressure: '118/76', oxygen: '97%', temperature: '36.7 C' },
  { date: '10 Mar', heartRate: '75 bpm', bloodPressure: '122/84', oxygen: '99%', temperature: '36.4 C' }
];

export default function Vitals() {
  const [vitals, setVitals] = useState(sampleVitals);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let isMounted = true;

    const fetchVitals = async () => {
      try {
        const response = await fetch('/api/vitals');
        if (!response.ok) {
          throw new Error('Failed to fetch patient vitals.');
        }
        const data = await response.json();
        const records = Array.isArray(data) ? data : data?.vitals;
        if (isMounted && Array.isArray(records) && records.length > 0) {
          setVitals(records);
        }
        if (isMounted) {
          setError('');
        }
      } catch (err) {
        if (isMounted) {
          setError(err.message || 'Unable to load vitals right now.');
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    fetchVitals();
    return () => { isMounted = false; };
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 px-6 py-10">
      <div className="mx-auto w-full max-w-5xl">
        <div className="mb-6">
          <h1 className="text-3xl font-semibold text-slate-900">Patient Vital Records</h1>
          <p className="mt-2 text-slate-600">
            Securely view and track patient vital records stored in the system.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white/90 p-6 shadow-sm">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-lg font-semibold text-slate-800">Recent Vitals</h2>
            {loading && (
              <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-600">
                Loading...
              </span>
            )}
          </div>

          {error && (
            <div className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-700">
              {error}
            </div>
          )}

          <div className="overflow-x-auto">
            <table className="w-full border-collapse text-left text-sm">
              <thead className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="py-3 pr-4 font-semibold">Date</th>
                  <th className="py-3 pr-4 font-semibold">Heart Rate</th>
                  <th className="py-3 pr-4 font-semibold">Blood Pressure</th>
                  <th className="py-3 pr-4 font-semibold">Oxygen</th>
                  <th className="py-3 font-semibold">Temperature</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {vitals.map((record, index) => (
                  <tr key={`${record.date}-${index}`} className="hover:bg-slate-50">
                    <td className="py-3 pr-4 font-medium text-slate-900">{record.date}</td>
                    <td className="py-3 pr-4">{record.heartRate}</td>
                    <td className="py-3 pr-4">{record.bloodPressure}</td>
                    <td className="py-3 pr-4">{record.oxygen}</td>
                    <td className="py-3">{record.temperature}</td>
                  </tr>
                ))}
                {vitals.length === 0 && !loading && (
                  <tr>
                    <td className="py-6 text-center text-slate-500" colSpan={5}>
                      No vitals recorded yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
