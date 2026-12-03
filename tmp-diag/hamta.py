import sys, hashlib
from pathlib import Path
from kommunhandlingar import frontmatter
from kommunhandlingar.hamtning import installningar
from kommunhandlingar.hamtning.klient import Klient
data = Path("data")
klient = Klient(installningar.las(data.parent / installningar.VAR))
for fil in sys.argv[2:]:
    text = (data / fil).read_text()
    falt = frontmatter.las(text) if hasattr(frontmatter, "las") else None
    ut = Path(sys.argv[1]) / (fil.replace("/", "__").replace(".md", ".pdf"))
    if not ut.exists():
        try:
            klient.fil(falt["kalla_url"], ut)
        except Exception as e:
            print(fil, "FEL", falt["kalla_url"], e); continue
    print(fil, hashlib.sha256(ut.read_bytes()).hexdigest() == falt["sha256"])
