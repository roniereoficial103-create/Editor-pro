import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
sr=48000; rng=np.random.default_rng(23); out=np.zeros((int(37.833333*sr),2))
def add(at,kind,g):
 d={'sw':.36,'hit':.25,'click':.085,'logo':.8,'tool':.24}[kind]; t=np.arange(int(sr*d))/sr; n=rng.normal(0,1,len(t)); u=t/d
 if kind=='sw':
  x=sosfilt(butter(2,[350,6500],fs=sr,btype='bandpass',output='sos'),n)*np.sin(np.pi*u)**2*.55; x+=.12*np.sin(2*np.pi*(190*t+900*t*t))*np.sin(np.pi*u)**2
 elif kind=='hit': x=.7*np.sin(2*np.pi*(85*t-75*t*t))*np.exp(-t*23)+.22*sosfilt(butter(2,1800,fs=sr,output='sos'),n)*np.exp(-t*35)
 elif kind=='click': x=(.45*np.sin(2*np.pi*1050*t)+.3*sosfilt(butter(2,[1400,6500],fs=sr,btype='bandpass',output='sos'),n))*np.exp(-t*65)
 elif kind=='tool': x=sosfilt(butter(2,[800,4500],fs=sr,btype='bandpass',output='sos'),n)*np.sin(np.pi*u)**2*.45
 else: x=(.45*np.sin(2*np.pi*70*t)*np.exp(-t*9)+.13*(np.sin(2*np.pi*440*t)+np.sin(2*np.pi*660*t))*np.exp(-t*5))*np.minimum(t/.012,1)
 x*=np.minimum(t/.005,1)*np.minimum((d-t)/.015,1)*g; i=max(0,int(at*sr)); l=min(len(x),len(out)-i); out[i:i+l,0]+=x[:l];out[i:i+l,1]+=x[:l]*.92
for a in [1.1,2.533,3.8,5.2,5.967,7.933,10.233,11.667,14.033,32.067,33.733,35.367]: add(a-.18,'sw',.13)
for a in [.12,3.8,5.2,5.967,7.933,10.233,14.033,32.067]: add(a,'hit',.11)
for a in [.68,4.5,5.45,5.65,7.1,9.1,12.9,15.1,34.3]: add(a,'click',.085)
for a in [16.067,17.333,18.733,20.767,22.167,23.567,24.867,26.667,28.167,29.7]: add(a-.10,'sw',.065)
for a in [16.15,20.9,24.95]: add(a,'tool',.07)
add(35.367,'logo',.19)
write('/tmp/sfx.wav',sr,(np.clip(out,-1,1)*32767).astype(np.int16))
