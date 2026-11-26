from splent_framework.repositories.BaseRepository import BaseRepository

from splent_io.splent_feature_lab_vscode.models import LabTunnel


class LabTunnelRepository(BaseRepository):
    def __init__(self):
        super().__init__(LabTunnel)
