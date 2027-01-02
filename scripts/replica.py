"""Project-local checkpoints for a GLB replica. Run from a trusted project with its local three installation."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

STAGES = ('research', 'design', 'blockout', 'build', 'review')
QUESTIONS = {
    'shell': '尺寸口径、六面轮廓、斜角跨缝、开孔与壳内面如何对应？',
    'assembly': '拆前、取下、翻面及留置件能否确定唯一安装归属？',
    'drive': '动力源、负载、支承与传动类型有何证据？哪一段不可见？',
    'electronics': '板形、双面器件、触点、排线两端和活动余量在哪里？',
    'optics': '物像方向、组片、遮罩、光阑、移动组和镜筒接口如何排列？',
    'controls': '每档的活动件、固定标记、限位和关联显示如何对应？',
}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('action', choices=['init','status','record','verify'])
parser.add_argument('directory', type=Path, help='Dedicated project spec directory')
parser.add_argument('--device')
parser.add_argument('--stage', choices=STAGES)
parser.add_argument('--bpy', default=sys.executable, help='Python interpreter with bpy')
args = parser.parse_args()
base = args.directory.resolve()
plan = base/'replica.json'
log = base/'checkpoints.json'
scripts = Path(__file__).resolve().parent

def save(path, value):
    text = json.dumps(value, ensure_ascii=False, indent=2)+'\n'
    if path.exists():
        tmp = path.with_suffix('.json.tmp')
        with tmp.open('x') as stream:
            stream.write(text)
        tmp.replace(path)
    else:
        with path.open('x') as stream:
            stream.write(text)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def filled(value):
    return isinstance(value,str) and bool(value.strip())

def file(name):
    require(filled(name), '缺少文件路径')
    path = (base/name).resolve()
    require(path.is_file() and path.stat().st_size, f'文件不存在或为空 {path}')
    return path

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True).encode())

def init():
    require(filled(args.device), 'init 需要 --device 型号及版本')
    require(not plan.exists() and not log.exists(), '已有计划或检查记录，请用 status')
    base.mkdir(parents=True,exist_ok=True)
    rows = {k:dict(question=q,decision='',sources=[],finding='',limit='',nodes=[],test='')
            for k,q in QUESTIONS.items()}
    save(plan,dict(device=args.device,states=[],sources={},items=rows,
                   outputs=dict(glb='',root='',exclude='',count=None),
                   **{stage:dict(note='',files=[]) for stage in STAGES}))
    print(plan)

def inspect(data, stage):
    items = data['items']
    require(items and isinstance(items,dict), '缺少部件问题')
    if stage == 'research':
        require(filled(data['device']) and isinstance(data['states'],list) and data['states']
                and all(map(filled,data['states'])), '填写设备版本和工作状态 states')
        used, errors = set(), []
        for key,row in items.items():
            decision = row['decision']
            if decision not in ('direct','inferred','absent','defer','out') or not filled(row['question']):
                errors.append(key+' 待查 '+row['question'])
                continue
            if decision != 'direct' and not filled(row['limit']):
                errors.append(key+' 缺少限制、追查结果或排除理由')
            ids = row['sources']
            if not isinstance(ids,list) or (decision in ('direct','inferred','absent') and
                    (not ids or not filled(row['finding']))):
                errors.append(key+' 缺少依据和观察')
                continue
            for ref in ids:
                src = data['sources'].get(ref,{})
                if not all(filled(src.get(k)) for k in ('locator','version','fact')):
                    errors.append(f'{key} {ref} 缺定位、版本或可见事实')
                used.add(ref)
        if errors:
            raise ValueError('\n'.join(errors))
        require(used == set(data['sources']), '未分配的证据 '+str(set(data['sources'])-used))
        return [data['device'],data['states'],data['sources'],
                {k:{n:v for n,v in r.items() if n not in ('nodes','test','result','passed')}
                 for k,r in items.items()}]
    active = {k:r for k,r in items.items() if r['decision'] in ('direct','inferred')}
    if stage == 'design':
        require(active, '没有可以实施的项目，止于评估')
        for key,row in active.items():
            require(isinstance(row['nodes'],list) and row['nodes'] and all(map(filled,row['nodes']))
                    and filled(row['test']), key+' 缺少交付分组名或验收条件')
        return {k:[r['nodes'],r['test']] for k,r in items.items() if r['decision'] in ('direct','inferred','absent')}
    if stage == 'build':
        out = data['outputs']
        require(filled(out['root']), '填写 outputs.root')
        require(type(out['count']) is int and out['count']>0, '填写基于设计的 outputs.count')
        return [out,{k:digest(file(out[k]).read_bytes()) for k in
                     ('glb','blend','html','baseline') if k=='glb' or out.get(k)}]
    if stage == 'review':
        for key,row in active.items():
            require(filled(row.get('result')), key+' 缺实测结论 result')
            require(row.get('passed') is True, key+' 未通过，修正并复验')
        return {k:r['result'] for k,r in active.items()}

def audit(data):
    out = data['outputs']
    cmd = ['node',str(scripts/'check_glb.mjs'),str(file(out['glb'])),
           '--root',out['root'],'--count',str(out['count'])]
    if out.get('exclude'):
        cmd += ['--exclude',out['exclude']]
    if out.get('baseline'):
        cmd += ['--baseline',str(file(out['baseline']))]
        if out.get('allow'):
            cmd += ['--allow',out['allow']]
    if out.get('html'):
        cmd += ['--html',str(file(out['html']))]
    report = json.loads(subprocess.check_output(cmd))
    names = [g['name'] for g in report['groups']]
    for key,row in data['items'].items():
        if row['decision']=='absent':
            require(not set(row['nodes']).intersection(names), key+' 出现应排除的组')
    require(len(names)==len(set(names)), '存在重名分组')
    expected = {n for r in data['items'].values() if r['decision'] in ('direct','inferred')
                for n in r['nodes']}
    require(not expected-set(names), '缺少设计节点 '+str(expected-set(names)))
    require(not set(names)-expected, '未分配依据的组 '+str(set(names)-expected))
    print('GLB',report['count'],'组，包络 mm',report['size'])
    if out.get('motion'):
        cmd = [args.bpy,str(scripts/'check_motion.py'),str(file(out['blend'])),out['root']]
        if out.get('frames'):
            cmd += ['--frames',*map(str,out['frames'])]
        subprocess.run(cmd,check=True)
    return report

def main():
    if args.action=='record' and not args.stage:
        parser.error('record requires --stage')
    if args.action=='init':
        return init()
    data = json.loads(plan.read_text())
    records = json.loads(log.read_text()) if log.exists() else {}
    previous = ''
    for stage in STAGES:
        try:
            inputs = inspect(data,stage)
            entry = data[stage]
            require(filled(entry['note']) and isinstance(entry['files'],list) and entry['files'],
                    '填写本阶段 note 和 files，引用实际产物')
            files = {name:digest(file(name).read_bytes()) for name in entry['files']}
            mark = fingerprint([previous,stage,inputs,entry['note'],files])
            if args.action=='record' and args.stage==stage:
                if stage=='build':
                    records['inventory'] = audit(data)
                records[stage] = mark
                save(log,records)
                print('已记录',stage)
                return
            require(records.get(stage)==mark,'尚未记录或内容已变，复查后 record --stage '+stage)
            if args.action=='status' and args.stage==stage:
                print('已核对至',stage)
                return
            previous = mark
        except (ValueError,KeyError,TypeError,AttributeError) as exc:
            raise ValueError(f'{stage} | {exc}') from exc
    if args.action=='verify':
        audit(data)
    limits = {k:r['limit'] for k,r in data['items'].items() if r['decision'] in ('inferred','defer')}
    print('已记录全部阶段', '有限交付 '+str(limits) if limits else '无登记的推定或暂缓项')

try:
    main()
except (OSError,ValueError,KeyError,TypeError,AttributeError,subprocess.CalledProcessError) as exc:
    sys.exit(str(exc))
