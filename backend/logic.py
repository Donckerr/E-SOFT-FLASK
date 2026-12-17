import model
import db
import os
import io
import pandas as pd
import matplotlib.pyplot as plt

class LogicException(Exception):
    pass

class UnsupportedFileTypeException(LogicException):
    pass

class NotFoundException(LogicException):
    pass

class AnalysisLogic:
    def __init__(self):
        self._analysis_db = db.AnalysisDB()


    @staticmethod
    def _validate_analysis(analysis: model.AnalysisResult):
        if analysis is None:
            raise LogicException("analysis is None")
        if analysis.file_id is None:
            raise LogicException("file_id is None")

    def create(self, analysis: model.AnalysisResult) -> int:
        self._validate_analysis(analysis)
        try:
            return self._analysis_db.create(analysis)
        except db.DBException as ex:
            raise LogicException(f"failed CREATE operation with {ex}")

    def list(self) -> list[model.AnalysisResult]:
        try:
            return self._analysis_db.list()
        except db.DBException as ex:
            raise LogicException(f"failed LIST operation with {ex}")

    def read(self, _id: int) -> model.AnalysisResult:
            try:
                result = self._analysis_db.read(_id)
                if result is None:
                    raise NotFoundException(f"Analysis not found: {_id}")
                return result
            except db.DBException as ex:
                raise LogicException(f"failed READ operation with: {ex}")

    def update(self, _id: int, analysis: model.AnalysisResult) -> str:
        try:
            return self._analysis_db.update(_id, analysis)
        except db.DBException as ex:
            raise LogicException(f"failed UPDATE operation with: {ex}")

    def upload(self, uploaded_file: model.UploadedFile) -> str:
        file_stream = io.BytesIO(uploaded_file.data)
        extension = os.path.splitext(uploaded_file.filename)[1]
        if extension.lower() in ('.csv', '.xlsx'):
            try:
                file_id = db.create(uploaded_file)
                df = pd.read_csv(file_stream) if extension.lower() == '.csv' else pd.read_excel(file_stream)
                df_cleaned = self.clean_data(df)
                analysis = self.analyze_data(df_cleaned, file_id=file_id)
                return self._analysis_db.create(analysis)
            except db.DBException as ex:
                raise LogicException(f"failed UPLOAD operation with: {ex}")
        else:
            raise UnsupportedFileTypeException(f"Unsupported file type: {extension}")

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        df_cleaned = df.drop_duplicates().copy()
        numeric_columns = df_cleaned.select_dtypes(include=['number', ])
        numeric_columns = numeric_columns.fillna(numeric_columns.mean())
        df_cleaned[numeric_columns.columns] = numeric_columns
        text_columns = df_cleaned.select_dtypes(include=['object', 'string'])
        text_columns = text_columns.fillna(text_columns.mode().iloc[0])
        df_cleaned[text_columns.columns] = text_columns
        return df_cleaned

    def get_clean_data(self, file_id: int) -> pd.DataFrame:
        try:
            uploaded_file = db.search_file_by_id(file_id)
            if uploaded_file is None:
                raise NotFoundException(f"Uploaded file not found for file_id: {file_id}")
            file_stream = io.BytesIO(uploaded_file.data)
            extension = os.path.splitext(uploaded_file.filename)[1]
            df = pd.read_csv(file_stream) if extension.lower() == '.csv' else pd.read_excel(file_stream)
            return self.clean_data(df)
        except db.DBException as ex:
            raise LogicException(f"failed GET CLEAN DATA operation with: {ex}")

    def analyze_data(self, df_cleaned: pd.DataFrame, file_id: int) -> model.AnalysisResult:
        numeric_columns = df_cleaned.select_dtypes(include=['number'])
        mean = numeric_columns.mean().to_dict()
        median = numeric_columns.median().to_dict()
        correlation = numeric_columns.corr().to_dict()
        return model.AnalysisResult(file_id=file_id, mean=mean, median=median, correlation=correlation)

    def get_stats(self, file_id: int) -> dict:
        try:
            analysis = self._analysis_db.read_by_file_id(file_id)
            if analysis is None:
                raise NotFoundException(f"Analysis not found for file_id: {file_id}")
            return {
                "mean": analysis.mean,
                "median": analysis.median,
                "correlation": analysis.correlation
            }
        except db.DBException as ex:
            raise LogicException(f"failed GET STATS operation with: {ex}")

    def get_plot(self, file_id: int) -> bytes:
        try:
            analysis = self._analysis_db.read_by_file_id(file_id)
            if analysis is None:
                raise NotFoundException(f"Analysis not found for file_id: {file_id}")
            correlation_df = pd.DataFrame(analysis.correlation)
            plt.figure(figsize=(10, 8))
            plt.matshow(correlation_df, fignum=1)
            plt.colorbar()
            plt.xticks(range(len(correlation_df.columns)), correlation_df.columns, rotation=90)
            plt.yticks(range(len(correlation_df.columns)), correlation_df.columns)
            plt.title('Correlation Matrix', pad=20)
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            return buf.getvalue()
        except db.DBException as ex:
            raise LogicException(f"failed GET PLOT operation with: {ex}")

    def delete(self, _id: int):
        try:
            return self._analysis_db.delete(_id)
        except db.DBException as ex:
            raise LogicException(f"failed DELETE operation with: {ex}")    