"""从 Sample.lean 构建，只使用 Std。按旧稿的同一导出和白名单流程独立重放。"""
from pathlib import Path
import argparse
import lzma
import os
import shutil
import tempfile
from 内核工具 import invoke, scan, checkfile, sha, linehash, ok

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--lean-only", action="store_true", help="仅从源码编译并输出类型与公理")
mode.add_argument("--replay", action="store_true", help="仅用 Nanoda 重放随稿导出")
args = parser.parse_args()


def executable(key, name):
    tool = shutil.which(os.environ.get(key) or name)
    if tool is None:
        parser.error(f"请将 {name} 加入 PATH 或设置 {key}")
    return Path(tool).absolute()


if not args.replay:
    lean = executable("LEAN_EXE", "lean")
if not args.lean_only:
    nano = executable("NANODA_EXE", "nanoda_bin")
if not args.lean_only and not args.replay:
    if not os.environ.get("LEAN_EXPORT_SRC"):
        parser.error("请将 LEAN_EXPORT_SRC 设为含有 Main.lean 和 Export.lean 的导出器源码目录")
    export = Path(os.environ["LEAN_EXPORT_SRC"]).resolve()
names=['Observable.Sample.'+n for n in ('scalar','heavy','fold_pair')]
if args.replay:
    with tempfile.TemporaryDirectory(prefix='coherence-') as tmp:
        d=Path(tmp)
        data=d/'Sample.ndjson'
        with lzma.open(here/'Sample.ndjson.xz','rb') as src,data.open('wb') as out:
            shutil.copyfileobj(src,out)
        ok(sha(data) == '1efb47e5f5f94a68edbe4189b1bd607a281814e4da7c77e1e40425ae4a8494f6', '导出校验失败')
        print('导出',sha(data),'公理、命题总数与记录数',scan(data,names))
        print(checkfile(d,nano,data,os.environ.copy(),targets=names))
    raise SystemExit(0)
with tempfile.TemporaryDirectory(prefix='coherence-') as tmp:
    d=Path(tmp)
    # Keep the repository toolchain visible to elan inside the temporary directory.
    shutil.copyfile(here.parents[1]/'lean-toolchain', d/'lean-toolchain')
    env={**os.environ,'LEAN_PATH':str(d)}
    version = invoke([lean,'--version'],d,env)
    print(version)
    ok('version 4.27.0,' in version, '请使用 Lean 4.27.0')
    for name,expect in [('Main.lean','bd8e350903f1382b25fe767f9086dd9882000f01085f7046ea06545e7848842a'),
                        ('Export.lean','c1c154a1b5d308acb6db78f9bfe8663c7f06c2e7ea288b31ff4e70f0225af704')]:
        if args.lean_only: break
        ok(linehash(export/name)==expect,'导出工具版本不符')
        shutil.copyfile(export/name,d/name)
    shutil.copyfile(here/'Sample.lean',d/'Sample.lean')
    print('Sample.lean',sha(d/'Sample.lean'))
    for m in (('Sample',) if args.lean_only else ('Export','Sample')):
        print(invoke([lean,'--trust=0','-DwarningAsError=true','-o',m+'.olean',m+'.lean'],d,env))
    if args.lean_only:
        print('仅 Lean 编译')
        raise SystemExit(0)
    data=d/'Sample.ndjson'
    invoke([lean,'--run','Main.lean','Sample','--',*names],d,env,output=data)
    print('导出',sha(data),data.stat().st_size)
    print('公理、命题总数与记录数',scan(data,names))
    print('Nanoda',sha(nano))
    print(checkfile(d,nano,data,env,targets=names))
    print(data.with_suffix('.types.txt').read_text('utf8'))
    src='import Sample\nexample : Observable.Sample.cap (1:Int) (1+1) ≤ 1 * Observable.Sample.cap (1:Int) 1 := by decide\n'
    (d/'Bad.lean').write_text(src,'utf8')
    log=invoke([lean,'--trust=0','Bad.lean'],d,env,fail=True)
    ok('decide' in log and 'false' in log,log)
    print('故意将系数 4 改成 1，Lean 拒绝。',log[:350])
    print('OK')
