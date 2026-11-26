from splent_io.splent_feature_lab_vscode.models import LabVscode
from splent_framework.repositories.BaseRepository import BaseRepository


class LabVscodeRepository(BaseRepository):
    def __init__(self):
        super().__init__(LabVscode)
