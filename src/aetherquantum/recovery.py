"""Atomic recovery manifests; never replace the user's original document."""
from pathlib import Path
from dataclasses import replace
from .project import save_project,load_project
from .model import identity
from .errors import ValidationError

class RecoveryStore:
    def __init__(self,root):
        self.root=Path(root)
    def path(self,project_id):
        identity(project_id)
        return self.root/(project_id+".aqproj")
    def save(self,project):
        self.root.mkdir(parents=True,exist_ok=True)
        if self.root.is_symlink():raise ValidationError("unsafe recovery root")
        p=self.path(project.project_id)
        if p.is_symlink():raise ValidationError("unsafe recovery path")
        save_project(project,p)
        return p
    def list(self):
        if self.root.is_symlink():raise ValidationError("unsafe recovery root")
        return sorted((p for p in self.root.glob("*.aqproj") if not p.is_symlink()),key=lambda p:p.stat().st_mtime,reverse=True)
    def recover(self,path):
        p=Path(path)
        if p.parent!=self.root or p.is_symlink():raise ValidationError("not a local recovery manifest")
        project=load_project(p)
        if p!=self.path(project.project_id):raise ValidationError("recovery identity mismatch")
        return project
    def discard(self,project_id):
        p=self.path(project_id)
        if p.is_symlink():raise ValidationError("unsafe recovery path")
        # Assets remain content-addressed for explicit cleanup, not recursively deleted.
        p.unlink(missing_ok=True)
