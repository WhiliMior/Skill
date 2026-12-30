"""Purely synthetic interaction/recovery counterexamples; no network, browser or product."""
from dataclasses import dataclass, replace


@dataclass
class Job:
    phase: str                    # unsent, unknown, local-ready, settled
    owner: str = 'sample-owner'
    target: str = 'sample-report'
    revision: int = 1
    accepted: bool = True
    authority: bool = True
    final_artifact: bool = True
    attempt: int = 0
    dispatched: int = 0
    local_writes: int = 0
    reads: int = 0
    fee_notice: bool = True


def recover(j, identity, *, receipt=False, explicit_safe_retry=False):
    """Model a *bounded* read and authority-based local continuation, not a real ledger."""
    new = replace(j)
    if identity != (j.owner, j.target, j.revision) or not j.authority:
        return new, 'choice-needed'
    if j.phase == 'unknown':
        if j.reads < 2:
            new.reads += 1
            if receipt:
                new.phase = 'settled'
        return new, 'pending' if new.phase != 'settled' else 'done'
    if j.phase == 'local-ready' and j.accepted and j.final_artifact:
        new.phase = 'settled'; new.local_writes += 1
        return new, 'done'
    if j.phase == 'unsent' and explicit_safe_retry and j.accepted and j.attempt == 0:
        new.attempt += 1; new.dispatched += 1; new.phase = 'unknown'
        return new, 'pending'
    return new, 'done' if j.phase == 'settled' else 'choice-needed'


def view(j, status):
    # Keep needed price/permission/choice/status; the internal recovery step is not a user choice.
    return {'status': status, 'fee_notice': j.fee_notice,
            'accept_sample': not j.accepted and j.phase == 'local-ready',
            'authorize_action': not j.authority}


def projection_ok(ui, j, status):
    # Only these statuses, necessary notices and actual choices belong in this toy application.
    required = view(j,status)
    return ui == required


@dataclass(frozen=True)
class Box:
    name: str; xywh: tuple; z: int; pointer: bool = True
    visible: bool = True; enabled: bool = True


def contains(box, x, y):
    a,b,w,h=box.xywh
    return a <= x < a+w and b <= y < b+h


def hit(boxes, pos):
    # Deliberately just a toy hit map; not CSS, focus engine or accessibility testing.
    return next((b for b in sorted(boxes, key=lambda q:q.z, reverse=True)
                 if b.visible and b.pointer and contains(b,*pos)),None)


def can_act(target, boxes, *, pos, focus, viewport):
    on = hit(boxes,pos)
    width,height=viewport
    a,b,w,h=target.xywh
    return (target.visible and target.enabled and on == target and focus == target.name
            and 0 <= a and 0 <= b and a+w <= width and b+h <= height)


def main():
    results=[]
    def check(name,val):
        assert val,name
        results.append(name); print('PASS',name)
    ident=('sample-owner','sample-report',1)
    known,status=recover(Job('unsent'),ident,explicit_safe_retry=True)
    again,_=recover(known,ident,explicit_safe_retry=True)
    check('known-unsent-explicit-boundary',known.dispatched==again.dispatched==1)
    blocked,_=recover(Job('unsent'),ident)
    check('no-retry-approval-no-dispatch',blocked.dispatched==0)
    u=Job('unknown',dispatched=1)
    u1,s=recover(u,ident); u2,_=recover(u1,ident); u3,_=recover(u2,ident)
    check('unknown-bounded-read-only',u3.reads==2 and u3.dispatched==1 and s=='pending')
    old_naive=replace(u,dispatched=u.dispatched+1)
    check('reject-naive-hidden-replay',old_naive.dispatched!=u3.dispatched)
    r,s=recover(u,ident,receipt=True)
    check('existing-receipt-resolves-no-new-request',r.phase=='settled' and r.dispatched==1 and s=='done')
    a,s=recover(Job('local-ready'),ident); a2,_=recover(a,ident)
    check('accepted-local-finalization-once',a.local_writes==a2.local_writes==1 and a.dispatched==0)
    n,s=recover(Job('local-ready',accepted=False),ident)
    check('unaccepted-preview-remains-choice',n.local_writes==0 and view(n,s)['accept_sample'])
    bad,s=recover(Job('local-ready',final_artifact=False),ident)
    check('missing-real-artifact-no-false-ready',bad.phase=='local-ready' and bad.local_writes==0 and s!='done')
    for wrong in [('other-owner','sample-report',1),('sample-owner','other-target',1),('sample-owner','sample-report',2)]:
        q,_=recover(Job('local-ready'),wrong)
        assert q.local_writes==q.dispatched==0
    check('wrong-owner-target-revision-no-action',True)
    q,s=recover(Job('unsent',authority=False),ident,explicit_safe_retry=True)
    check('real-fee-and-permission-remain-visible',view(q,s)['fee_notice'] and view(q,s)['authorize_action'] and not q.dispatched)
    check('reject-price-hidden-by-minimalism',not projection_ok(dict(view(q,s),fee_notice=False),q,s))
    check('reject-manual-internal-status-control',not projection_ok(dict(view(u3,'pending'),manual_check=True),u3,'pending') and projection_ok(view(u3,'pending'),u3,'pending'))
    check('reject-false-completion-projection',not projection_ok(view(u3,'done'),u3,'pending'))
    base=Box('choose',(30,15,40,30),1)
    pos=(50,30); focus='choose'; viewport=(160,100)
    check('target-hittable-and-focused',can_act(base,[base],pos=pos,focus=focus,viewport=viewport))
    cover=Box('clear-overlay',(30,15,40,30),2)
    check('visible-target-under-hit-blocker-rejected',base.visible and not can_act(base,[base,cover],pos=pos,focus=focus,viewport=viewport))
    decor=replace(cover,pointer=False)
    check('noninteractive-decoration-not-blanket-rejected',can_act(base,[base,decor],pos=pos,focus=focus,viewport=viewport))
    check('resize-clipping-or-stale-focus-rejected',not can_act(base,[base],pos=pos,focus=focus,viewport=(60,100)) and not can_act(base,[base],pos=pos,focus='retired',viewport=viewport))
    moved=replace(base,xywh=(10,10,30,30))
    check('realigned-target-focus-usable',can_act(moved,[moved],pos=(25,25),focus=focus,viewport=(60,100)))
    print(f'{len(results)}/{len(results)} synthetic assertions; not browser, live service, production or payment proof')


if __name__ == '__main__':
    main()
