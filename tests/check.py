import json
import hashlib
import pathlib
import sys
import subprocess
import yaml

root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'openbot'))
from start import restrict

config = yaml.safe_load((root / 'openbot/config.yaml').read_text())
assert config["ingress"] and config["ingress_port"] == 8099 and config["apparmor"]
assert (root / "openbot/CHANGELOG.md").read_text().startswith("## " + config["version"] + "\n")
version = config['version'].split('-')[0]
docker = (root / 'openbot/Dockerfile').read_text()
assert docker.startswith(f'FROM ghcr.io/openbot-hub/openbot:{version}\n')
assert f'/v{version}/docker/seccomp.json' in docker
assert set(config['arch']) == {'amd64', 'aarch64'}
assert config['backup'] == 'cold' and config['timeout'] >= 60
for key in ('privileged', 'docker_api', 'hassio_api', 'host_network', 'ports', 'map'):
    assert not config.get(key)
raw = pathlib.Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest() in docker
try:
    restrict({'defaultAction': 'SCMP_ACT_ALLOW'})
except ValueError:
    pass
else:
    raise AssertionError('Accepted unknown profile')
restrict(json.loads(raw))
status = dict(line.split(':', 1) for line in pathlib.Path('/proc/self/status').read_text().splitlines())
assert int(status['NoNewPrivs']) == 1 and int(status['Seccomp']) == 2
subprocess.run(['/usr/bin/true'], check=True)
print('Configuration, version and native filter checks passed')
