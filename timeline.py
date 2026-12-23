"""Timeline validation and speech-aware cut planning."""
import math

def speech_ranges(words, duration, gap=0.85, padding=0.18):
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid duration")
    ranges=[]
    for word in sorted(words,key=lambda w:w["start"]):
        start,end=float(word["start"]),float(word["end"])
        if not (math.isfinite(start) and math.isfinite(end) and 0<=start<end<=duration+0.1):
            raise ValueError("Invalid word timestamps")
        a,b=max(0,start-padding),min(duration,end+padding)
        if ranges and a-ranges[-1][1]<=gap:
            ranges[-1][1]=max(ranges[-1][1],b)
        else:
            ranges.append([a,b])
    return ranges or [[0,duration]]

def validate_cuts(cuts,durations):
    if not cuts:
        raise ValueError("Empty timeline")
    result=[]
    for cut in cuts:
        index=cut["source"]
        if type(index) is not int or not 0<=index<len(durations):
            raise ValueError("Unknown source")
        a,b=float(cut["start"]),float(cut["end"])
        if not (math.isfinite(a) and math.isfinite(b) and 0<=a<b<=durations[index]):
            raise ValueError("Cut outside source")
        result.append({"source":index,"start":a,"end":b})
    return result

def remap_words(words,cuts,source=0):
    result=[]
    offset=0.0
    for cut in cuts:
        a,b=cut["start"],cut["end"]
        if cut["source"]==source:
            for word in words:
                if word["end"]>a and word["start"]<b:
                    if word["start"]<a-0.001 or word["end"]>b+0.001:
                        raise ValueError("Cut intersects a spoken word")
                    result.append({**word,"start":offset+word["start"]-a,
                                   "end":offset+word["end"]-a})
        offset+=b-a
    return result
