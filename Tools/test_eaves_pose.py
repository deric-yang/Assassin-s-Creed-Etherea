"""Exercise both missed samples and an impossible wrist snap on a *copy* of a capture."""
import argparse
import csv
from pathlib import Path
import shutil
import tempfile

import numpy as np

from scipy.spatial.transform import Rotation

from eaves_pose import assess, verify, within_takes


def variable_clock():
    dt = np.array([.011, .022, .010, .041, .017, .026, .014])
    times = np.r_[0., np.cumsum(dt[:-1])]
    active = np.array([0,1,2,4,5,6])
    ends, lengths = within_takes(active,times,dt)
    assert list(ends)==[1,2,4,5] and list(lengths)==[3,3]
    for wrong in (np.r_[0.,np.cumsum(dt[1:])], times+(times>.03)*.015):
        try:
            within_takes(active,wrong,dt)
        except ValueError as error:
            assert 'Nonconsecutive' in str(error)
        else:
            raise AssertionError('Wrong interval accepted')
    print('Verified intervals before clock advance and rejected missing time')


def run(source):
    if not __debug__:
        raise ValueError('Run pose tests without -O')
    if 'GiftsCatch' not in source.name:
        raise ValueError('Use a 30 Hz heronEavesReedsGiftsCatchHUD capture')
    with (source/'Skeleton.csv').open(encoding='utf-8-sig') as f:
        clean = list(csv.DictReader(f))
    active = [i for i, row in enumerate(clean) if int(row['id']) == 0 and
              row['clip'] == 'Gather' and float(row['blend']) > .93]
    cuts = [i for i, x in enumerate(active) if i == 0 or active[i-1] != x-1] + [len(active)]
    assert len(cuts) == 18
    run = active[cuts[1]:cuts[2]]
    pivot = run[len(run)//2]

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)/source.name
        work.mkdir()
        shutil.copyfile(source/'report.json', work/'report.json')

        def trial(rows, expected=''):
            with (work/'Skeleton.csv').open('w', encoding='utf8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=clean[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            try:
                reading = assess(work.parent, work.name)
                verify(reading)
            except (AssertionError, ValueError) as error:
                if not expected or expected not in str(error):
                    raise
                print('Rejected:', str(error))
            else:
                if expected:
                    raise AssertionError('Accepted invalid capture, expected ' + expected)
                grasp = reading['Gather']
                assert grasp['pairs'] == len(active)-17
                print('Accepted:', grasp['takes'], 'takes,', grasp['pairs'], 'pairs')

        trial(clean)
        # Keep the palm and thumb axes untouched on the neighbouring frames.
        keys = ['hand_l.' + k for k in 'ijkw']
        wrist = Rotation.from_quat([float(clean[pivot][k]) for k in keys])
        snap = wrist * Rotation.from_euler('x', 90, degrees=True)
        damaged = clean.copy()
        damaged[pivot] = {**clean[pivot], **dict(zip(keys, snap.as_quat()))}
        trial(damaged, 'inspect discontinuity')
        trial(clean[:pivot] + clean[pivot+1:], 'Nonconsecutive rows')
        missing = clean.copy()
        for i in run:
            missing[i] = dict(clean[i], clip='Rest')
        trial(missing, 'seventeen complete')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path)
    variable_clock()
    run(parser.parse_args().capture)
