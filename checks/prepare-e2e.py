"""Build a disposable test context. The original application lacks draft edit/delete."""
from pathlib import Path
import shutil
import sys

base = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=True, parents=True)
for name in ['Dockerfile', '.dockerignore', 'docker-compose.yml', 'backend/pom.xml']:
    (out/name).parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(base/name, out/name)
for name in ['frontend','backend/src/main','nginx']:
    shutil.copytree(base/name, out/name)
shutil.copyfile(base/'checks/DraftTestController.java', out/'backend/src/main/java/ir/ac/sharif/selab/web/DraftTestController.java')
shutil.copyfile(base/'checks/draft.js', out/'frontend/src/views/draft.js')
target = out/'frontend/src/views/courses.js'
source = target.read_text()
marker = '  if (canEnroll) {'
assert source.count(marker) == 1
target.write_text("import { draftControls } from './draft.js';\n" + source.replace(
    marker, '  draftControls(course, actions, refresh);\n' + marker))
