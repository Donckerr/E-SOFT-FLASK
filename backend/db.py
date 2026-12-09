import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from model import Base, UploadedFile, AnalysisResult

load_dotenv()

DATABASE = os.getenv("URL")

if not DATABASE:
    raise RuntimeError("URL is not set")

engine = create_engine(DATABASE)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class DBException(Exception):
    pass

def init_db():
    Base.metadata.create_all(bind=engine)

def create(uploaded_file):
    session = SessionLocal()
    try:
        session.add(uploaded_file)
        session.flush()
        session.commit()
        file_id = uploaded_file.id
        return file_id
    except SQLAlchemyError:
        session.rollback()
        raise DBException("Ошибка добавления файла")
    finally:
        session.close()
        
def search_file_by_id(file_id):
    session = SessionLocal()
    try:
        file = session.get(UploadedFile, file_id)
        return file
    except SQLAlchemyError:
        raise DBException("Ошибка поиска файла")
    finally:
        session.close()

def delete_file(file_id):
    session = SessionLocal()
    try:
        file = session.get(UploadedFile, file_id)
        if file:
            session.delete(file)
            session.commit()
            return "Файл успешно удален"
        else:
            return f"Файл не найден: {file_id}"
    except SQLAlchemyError:
        session.rollback()
        raise DBException("Ошибка удаления файла")
    finally:
        session.close()


class AnalysisDB:
    def create(self, analysis):
        session = SessionLocal()
        try:
            session.add(analysis)
            session.flush()
            session.commit()
            return analysis.id
        except SQLAlchemyError:
            session.rollback()
            raise DBException("Ошибка создания анализа")
        finally:
            session.close()

    def list(self):
        session = SessionLocal()
        try:
            return session.query(AnalysisResult).all()
        except SQLAlchemyError:
            raise DBException("Ошибка получения списка анализа")
        finally:
            session.close()

    def read(self, _id):
        session = SessionLocal()
        try:
            return session.get(AnalysisResult, _id)
        except SQLAlchemyError:
            raise DBException("Ошибка получения анализа")
        finally:
            session.close()

    def read_by_file_id(self, file_id):
        session = SessionLocal()
        try:
            return session.query(AnalysisResult).filter_by(file_id=file_id).first()
        except SQLAlchemyError:
            raise DBException("Ошибка получения анализа по file_id")
        finally:
            session.close()

    def update(self, _id, analysis):
        session = SessionLocal()
        try:
            existing_analysis = session.get(AnalysisResult, _id)
            if existing_analysis:
                existing_analysis.file_id = analysis.file_id
                existing_analysis.mean = analysis.mean
                existing_analysis.median = analysis.median
                existing_analysis.correlation = analysis.correlation
                session.commit()
            else:
                raise DBException(f"Анализ не найден: {_id}")
            return f"Анализ успешно обновлен: {_id}"
        except SQLAlchemyError:
            session.rollback()
            raise DBException("Ошибка обновления анализа")
        finally:
            session.close()

    def delete(self, _id):
        session = SessionLocal()
        try:
            analysis_to_delete = session.get(AnalysisResult, _id)
            if analysis_to_delete:
                session.delete(analysis_to_delete)
                session.commit()
            else:
                raise DBException(f"Анализ не найден: {_id}")
            return "Анализ успешно удален"
        except SQLAlchemyError:
            session.rollback()
            raise DBException("Ошибка удаления анализа")
        finally:
            session.close()