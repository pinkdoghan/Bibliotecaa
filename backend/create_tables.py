from database import Base, engine
import models  # noqa: F401 — importa os modelos para registrá-los no metadata

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Tabelas criadas com sucesso.")
