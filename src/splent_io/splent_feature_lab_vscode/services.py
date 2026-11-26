from splent_io.splent_feature_lab_vscode.repositories import LabVscodeRepository
from splent_framework.services.BaseService import BaseService


class LabVscodeService(BaseService):
    def __init__(self):
        super().__init__(LabVscodeRepository())
