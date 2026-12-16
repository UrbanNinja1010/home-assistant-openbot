"""Install a native-ABI subset of the pinned Docker policy before launching OpenBot."""
import ctypes as c
import json
import os
import platform
import subprocess
from pathlib import Path


class Comparison(c.Structure):
    _fields_ = [('arg', c.c_uint), ('op', c.c_int),
                ('a', c.c_uint64), ('b', c.c_uint64)]


def check(code):
    if code != 0:
        raise RuntimeError(f"libseccomp returned {code}")


def restrict(profile):
    arch = {'x86_64': 'amd64', 'aarch64': 'arm64'}[platform.machine()]
    lib = c.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype = c.c_void_p
    if profile['defaultAction'] != 'SCMP_ACT_ERRNO' or profile['defaultErrnoRet'] != 1:
        raise ValueError('Unexpected default policy')
    ctx = c.c_void_p(lib.seccomp_init(0x50001))  # EPERM
    if not ctx:
        raise RuntimeError('Cannot initialize seccomp')
    for rule in profile['syscalls']:
        inc, exc = rule.get('includes', {}), rule.get('excludes', {})
        # Chromium calls chroot inside its own user namespace. Permit the
        # syscall like Docker's default capability set, without granting a cap.
        if inc.get('caps') and rule['names'] != ['chroot']:
            continue
        if arch not in inc.get('arches', [arch]) or arch in exc.get('arches', []):
            continue
        if 'minKernel' in inc and tuple(map(int, platform.release().split('.')[:2])) < (4, 8):
            continue
        action = {'SCMP_ACT_ALLOW': 0x7fff0000,
                  'SCMP_ACT_ERRNO': 0x50000 | rule.get('errnoRet', 1)}[rule['action']]
        args = rule.get('args', [])
        comparisons = (Comparison * len(args))(*[
            Comparison(a['index'], {'SCMP_CMP_LT': 2, 'SCMP_CMP_LE': 3, 'SCMP_CMP_GE': 5, 'SCMP_CMP_GT': 6, 'SCMP_CMP_EQ': 4, 'SCMP_CMP_MASKED_EQ': 7}[a['op']],
                       a['value'], a.get('valueTwo', 0)) for a in args])
        for name in rule['names']:
            number = lib.seccomp_syscall_resolve_name(name.encode())
            if number < 0:  # unavailable on this ABI or library, keep denied
                continue
            check(lib.seccomp_rule_add_array(ctx, action, number, len(args), comparisons))
    check(lib.seccomp_load(ctx))  # also sets no_new_privs
    lib.seccomp_release(ctx)


def main():
    profile = json.loads(Path('/opt/ha-openbot/profile.json').read_text())
    # Only the mount point. Never follow user-controlled files inside the volume.
    os.chown('/data', 1000, 1000, follow_symlinks=False)
    os.setgroups([])
    os.setgid(1000)
    os.setuid(1000)
    os.chdir('/data')
    os.environ.update(HOME='/data', USER='openbot', LOGNAME='openbot')
    for key in ('SUPERVISOR_TOKEN', 'HASSIO_TOKEN'):
        os.environ.pop(key, None)
    restrict(profile)
    shm = os.statvfs('/dev/shm')
    print(f'OpenBot: UID {os.getuid()}, shared memory {shm.f_blocks * shm.f_frsize // 2**20} MiB', flush=True)
    if subprocess.call(['/usr/bin/unshare', '--user', '--map-root-user', 'true']):
        raise SystemExit('User namespaces unavailable. Keep protection enabled and report host details.')
    subprocess.Popen(["/usr/bin/python3", "-I", "/opt/ha-openbot/ingress.py"])
    os.execl('/usr/bin/tini', 'tini', '--', '/opt/OpenBot/app/resources/hosting/openbot-container')


if __name__ == '__main__':
    main()
