from backend.model import UploadedFile
from backend.logic import AnalysisLogic


logic = AnalysisLogic()


csv_data = """name,age,salary,city
Vlad,22,80000,Moscow
Anna,,90000,Moscow
Vlad,22,80000,Moscow
Petr,30,,SPb
"""


uploaded_file = UploadedFile(filename="test.csv", content_type="text/csv", data=csv_data.encode("utf-8")
)


try:
    analysis_id = logic.upload(uploaded_file)

    print(f"UPLOAD SUCCESS")
    print(f"Analysis id: {analysis_id}")

except Exception as ex:
    print(f"UPLOAD ERROR: {ex}")