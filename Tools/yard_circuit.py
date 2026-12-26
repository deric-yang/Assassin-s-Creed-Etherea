"""Follow the in-game White Alley guide on foot in all six orders.

Rebuild the authored graph independently of the runtime path solver. The
walk must reach the right floor and the intended witness. Query the game
guide at each bend, then check the change of goal when the courier leaves.
No avatar placements past the first point on the surface.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import permutations
from math import dist
from pathlib import Path
import re

from yard_story import backwater

ROOT = Path(__file__).resolve().parents[1]
CASES = ['Rounds'+''.join(order) for order in permutations('PCW')]
PAGES = dict(P=72,C=73,W=74,D=75)
SPOTS = dict(P='SnowWidow',C='OchreHand',W='CypressMan',D='JackalHelm')


def lanes():
    source = (ROOT/'Source/Bianjing/RiverDoorway.cpp').read_text('utf-8')
    plan = source.split('void LanePlan()',1)[1].split('void ChamberPlan()',1)[0]
    inline = (ROOT/'Source/Bianjing/RiverDoorway.h').read_text('utf-8')
    for symbol in ('Well','Mail'):
        value = re.search(r'FVector '+symbol+r'\(\)\{return (\{[^}]+\});',inline)
        plan = plan.replace(symbol+'()',value[1])
    bed,loft = re.search(r'Bed=([-\d.]+),Loft=([-\d.]+);',source).groups()
    by_name={'Bed':float(bed),'Loft':float(loft),'Bed+1.68':float(bed)+1.68}
    def point(expression):
        x,y,z=expression.strip('{}').split(',')
        return float(x),float(y),by_name[z] if z in by_name else float(z)

    graph = defaultdict(dict)
    for raw in re.findall(r'Walk\(\{(.+?)\}\);',plan,re.S):
        if 'Y' in raw:
            parallel = re.search(r'for\(const double Y:\{(.+?)\}\)',plan)[1].split(',')
        else:
            parallel = ('',)
        for y in parallel:
            points = [point(p) for p in re.findall(r'\{[^{}]+\}',raw.replace('Y',y))]
            if len(points)<2:
                raise ValueError('Check lane coordinates')
            for a,b in zip(points,points[1:]):
                graph[a][b]=graph[b][a]=dist(a,b)
    aims=re.findall(r'Aim\((\w+),(\{[^{}]+\})(?:,true)?\);',plan)
    if [n for n,_ in aims]!=['Paper','Clay','Wood','Pool','Pool']:
        raise ValueError('Check folded plan page order and both destinations at the pond')
    goals={k:point(p) for k,(_,p) in zip('PCWDM',aims)}
    if not set(goals.values())<=graph.keys():raise ValueError('Detached target')
    return graph,goals


def route(graph,start,finish):
    # Dijkstra from the target. Use the same three-dimensional distances
    # as the planner. Do not join an upper lane to what lies below it.
    from heapq import heappop,heappush
    queue=[(0.,finish)]
    costs={finish:0.}
    after={}
    while queue:
        length,v=heappop(queue)
        if length>costs[v]:continue
        if v==start:break
        for other,weight in graph[v].items():
            cost=length+weight
            if cost<costs.get(other,float('inf')):
                costs[other]=cost
                after[other]=v
                heappush(queue,(cost,other))
    point=start
    while point!=finish:
        point=after[point]
        yield point,costs[point]


def private(case):
    return case[-3:] in ('CWP','PCW','WPC')


def walk(case):
    if case=='Laneways':return lanes_walk()
    if case not in CASES:raise ValueError(case)
    graph,goals=lanes()
    wake=(ROOT/'Design/Boatwalk/Wake.txt').read_text('ascii').splitlines()
    if private(case):wake=backwater()
    entrance=wake.index('run - -206.32 49 -24.92')
    here=tuple(map(float,wake[entrance].split()[2:]))
    steps=wake[:entrance+1]
    for n,key in enumerate(case[-3:]+'D'):
        page=PAGES[key]
        dest=goals[key]
        steps.extend(['map -','wait - 1.32',f'folded - {page}'+(' grant' if not n else ''),
                      'wait Mark'+key+' 1.05','use -','map -','wait - .59'])
        start=wake.index('retainer - '+SPOTS[key]+' 0')-2
        target=tuple(map(float,wake[start].split()[2:5]))
        if dist(target,dest)>.01:raise ValueError((dest,wake[start]))
        for point,left in route(graph,here,dest):
            if point==dest:
                steps.append(wake[start])
            else:
                xyz=' '.join(f'{v:.4f}' for v in point)
                steps.append(f'go - {xyz} .232 .257 13')
            steps.append(f'doorstep - {page} 0 {left+(1.1 if left else .58):.3f}')
        here=dest
        close=wake.index('exit -',start)
        steps.extend(wake[start+1:close+2])
    # The page ID must remain pinned. Its destination moves from the
    # hearing room to the family letters. Walk up to the rail and read.
    steps.extend(['wait Return 2.876','retainer - JackalHelm 2','lake - '+('4' if private(case) else '7')])
    mark=wake.index('doorstep - 75 0 17')
    stop=wake.index('wait Shore 1.94')
    steps.extend(wake[mark:stop+1])
    if sum(x.startswith('place ') for x in steps)!=1:
        raise ValueError('The complete walk starts at the well')
    return steps


def return_lanes(graph,start):
    """Each street segment once in each direction, out of the well and back."""
    # Work with directed edges. Every vertex has equal in- and out-degree,
    # so we can join the loops without resetting the player at a crossroads.
    roads={v:list(edges) for v,edges in graph.items()}
    stack=[start]
    reverse=[]
    while stack:
        here=stack[-1]
        choices=roads[here]
        if not choices:
            reverse.append(stack.pop())
            continue
        # Prefer turning a corner over going straight back at a junction.
        after=next((v for v in choices if len(stack)<2 or v!=stack[-2]),choices[0])
        choices.remove(after)
        stack.append(after)
    points=reverse[::-1]
    edges={(a,b) for a,v in graph.items() for b in v}
    if points[0]!=points[-1] or len(points)!=len(edges)+1 or set(zip(points,points[1:]))!=edges:
        raise ValueError('Disconnected or missed lane')
    return points


def lanes_walk():
    graph,goals=lanes()
    wake=(ROOT/'Design/Boatwalk/Wake.txt').read_text('ascii').splitlines()
    # Test refusal, then approach the same well for a mask.
    intro=wake[:wake.index('mask - 0')+1]
    well=tuple(map(float,intro[intro.index('use -')-1].split()[2:5]))
    points=return_lanes(graph,well)
    rows=intro+['map -','wait - 1.37','folded - 72 grant','wait Candle 1.12',
                'use -','map -','wait - .54']
    for a,b in zip(points,points[1:]):
        # The two ends of a stair have separate height and guide checks.
        # Sprint on the long straight quays, allow time for the uphill return.
        gait='run' if dist(a,b)>14 else 'go'
        xyz=' '.join(f'{v:.4f}' for v in b)
        rows.append(f'{gait} - {xyz} .217 .26 17')
        leg=[b]+[p for p,_ in route(graph,b,goals['P'])]
        length=sum(dist(x,y) for x,y in zip(leg,leg[1:]))
        rows.append(f'doorstep - 72 0 {length+1.16:.3f}')
    rows.extend(['run - -171.7 5.9 0','go - -171.7 7.1 0 .21 .2 4',
                 'wait - .42','mask - -1','go Dawn -165 5.93 0','wait - 1.03'])
    return rows


def check_lanes(file,log):
    """Assess actual feet, including the height of each return approach."""
    import json
    from math import isfinite
    rows=file.read_text('utf-8-sig').splitlines()
    if rows!=lanes_walk():
        raise ValueError('Route or geometry changed since this run')
    report=json.loads(file.with_name('report.json').read_text('utf-8-sig'))
    graph,_=lanes()
    count=sum(len(v) for v in graph.values())
    if (report['completed']!=len(rows) or not report['pass'] or report['case']!=file.parent.name or report['resets'] or
        report.get('blocked',0) or report['blocked_unmasked']!=1 or report['placements']!=1 or
        report['on_foot']!=sum(s.startswith(('go ','run ')) for s in rows) or
        report['folded_maps']!=1 or report['marked_room']!=count):
        raise ValueError('Check the well, guide or returns in '+file.parent.name)
    traffic=re.findall(r'BIAN dawn [\d.]+ #(\d+) (.+?) at X=(\S+) Y=(\S+) Z=(\S+) mode (\d+)',
                       log.read_text('utf-8-sig',errors='replace'))
    if len(traffic)!=len(rows):
        raise ValueError('Missing approach records')
    observed=[]
    xys=[]
    heights=[]
    for n,(index,command,x,y,z,mode) in enumerate(traffic):
        if int(index)!=n or command!=rows[n]:
            raise ValueError(f'Incorrect command at {n}')
        if command.startswith('doorstep '):
            target=tuple(map(float,rows[n-1].split()[2:5]))
            feet=tuple(float(v)*.01 for v in (x,y,z))
            xys.append(dist(feet[:2],target[:2]))
            heights.append(abs(feet[2]-target[2]))
            if (mode!='0' or not all(map(isfinite,feet)) or xys[-1]>.275 or heights[-1]>.29):
                raise ValueError(f'Off course at {n}: {target}, {feet}, mode {mode}')
            observed.append(feet)
    if len(observed)!=count:
        raise ValueError('Not all landings observed')
    # The traveller records horizontal metres, with the initial placement
    # left out. Consecutive logged positions set a lower bound on odometry.
    samples=[(.01*float(x),.01*float(y)) for _,_,x,y,_,_ in traffic[1:]]
    lower=sum(dist(a,b) for a,b in zip(samples,samples[1:]))
    if not isfinite(lower) or not lower-.1<=report['metres']<=lower*1.105:
        raise ValueError('Check the recorded travel against the route')
    print(f'Largest error {max(xys):.3f} m on plan and {max(heights):.3f} m in height')
    print(len(graph),'nodes,',count,'directions,',round(report['metres'],2),'m travelled')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=CASES+['list','Laneways'])
    parser.add_argument('output',nargs='?',type=Path)
    parser.add_argument('--check',type=Path,metavar='LOG',help='Verify Laneways using the recorded walk and game log')
    args=parser.parse_args()
    if args.check:
        if args.case!='Laneways' or not args.output:
            parser.error('--check needs Laneways and its Walk.txt')
        check_lanes(args.output,args.check)
    elif args.case=='list':
        print(*CASES,sep='\n')
    elif args.output:
        with args.output.open('x',encoding='ascii',newline='\n') as out:
            print(*walk(args.case),sep='\n',file=out)
    else:
        print(*walk(args.case),sep='\n')
