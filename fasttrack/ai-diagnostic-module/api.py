import json
import sys

from diagnostic import get_embedder, predict_triage, train_demo_model


def main() -> None:
    raw = sys.stdin.read()
    payload = json.loads(raw or "{}")

    symptoms = payload.get("symptoms") or []
    vitals = payload.get("vitals") or {}

    embedder = get_embedder()
    model, model_source = train_demo_model(embedder)
    result = predict_triage(symptoms, vitals, embedder, model)
    result["model"] = f"{embedder.source} + {model_source}"

    sys.stdout.write(json.dumps(result))


if __name__ == "__main__":
    main()
