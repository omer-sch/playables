import sys, subprocess, numpy as np, librosa
SR=22050
for f in sys.argv[1:]:
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
    n=len(y); z=np.concatenate([y,y,y])
    S=np.abs(librosa.stft(z,n_fft=1024,hop_length=256)); flux=np.r_[0,np.sqrt((np.diff(np.log1p(S),axis=1).clip(0)**2).sum(0))]
    rms=librosa.feature.rms(y=z,frame_length=1024,hop_length=256)[0]
    seam=n//256; w=6
    fs=flux[seam-w:seam+w].max(); typ=np.percentile(flux[n//256:2*n//256],99)
    jump=20*np.log10((rms[seam:seam+8].mean()+1e-9)/(rms[seam-8:seam].mean()+1e-9))
    # first 300 ms of the file: is it a clean single source? energy rise vs 1s later
    print(f"{f.split('/')[-1]:18s} seam flux {fs:.1f} vs track p99 {typ:.1f} -> {'OK' if fs<=typ*1.05 else 'AUDIBLE?'}; level step {jump:+.1f} dB")
