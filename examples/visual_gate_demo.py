"""Synthetic gate demonstration, not game code, no user data. Standard library."""
import math, json
W,H=40,40
ROI=[y*W+x for y in range(14,26) for x in range(8,20)]
def board(noise=False,phase=0):
    return [((70 if (i%W+i//W+phase)%2 else 180) if noise and i in ROI else 104)
            if i in ROI else 40 for i in range(W*H)]
def transition(is_good):
    # A rendered input trace, not an event-loop/route callback trace.
    sample=[]
    for n in range(19):
        alpha=max(0,min(1,n/18))
        if is_good:
            t=n*1000/60
            a=alpha*alpha*(3-2*alpha)
        else:
            t=n*1000/60+(200 if n>=9 else 0)
            a=0 if n<9 else 1
        sample.append((t,round(40+140*a),n==18))
    return sample
def inspect(good):
    still=[board(not good,i) for i in range(12)]
    roi_flip=max(sum(abs(a[j]-b[j])>20 for j in ROI)/len(ROI)
                 for a,b in zip(still,still[1:]))
    seq=transition(good)
    gaps=[b[0]-a[0] for a,b in zip(seq,seq[1:])]
    jumps=[abs(b[1]-a[1])/140 for a,b in zip(seq,seq[1:])]
    report=dict(route_final=seq[-1][2], samples=len(seq), roi_pixels=len(ROI),
                max_roi_changed_fraction=round(roi_flip,4),
                max_presented_gap_ms=round(max(gaps),2),
                largest_normalized_visual_jump=round(max(jumps),4))
    report['visual_gate']=report['route_final'] and roi_flip<=.01 and max(gaps)<=50 and max(jumps)<=.2
    return report
out={'positive_continuous_transition_and_stable_layer':inspect(True),
     'negative_correct_route_but_noise_and_fast_cut':inspect(False),
     'limits':'Illustrative thresholds on synthetic pixel values only. Real 3D needs stable-world ROI, registered moving ROI, masks for legitimate animation, presentation instrumentation, and device-specific targets.'}
assert out['positive_continuous_transition_and_stable_layer']['visual_gate']
assert out['negative_correct_route_but_noise_and_fast_cut']['route_final']
assert not out['negative_correct_route_but_noise_and_fast_cut']['visual_gate']
print(json.dumps(out,indent=2))
