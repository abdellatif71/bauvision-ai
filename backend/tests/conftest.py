import os


# Die lokale .env kann in der Entwicklungsumgebung Groq aktivieren.
# Die automatisierte Test-Suite bleibt deterministisch im Mock-Modus.
os.environ["AI_PROVIDER_MODE"] = "mock"
os.environ["GROQ_API_KEY"] = ""
