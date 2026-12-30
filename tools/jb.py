"""JUCE MemoryBlock::toBase64Encoding / fromBase64Encoding ("<size>.<chars>", its own alphabet, bits LSB first)."""
A='.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+'
def decode(s):
    n,_,t=s.partition('.'); n=int(n); v=0
    for i,ch in enumerate(t): v|=A.index(ch)<<(6*i)
    return v.to_bytes((len(t)*6+7)//8,'little')[:n]
def encode(b):
    v=int.from_bytes(b,'little'); k=(len(b)*8+5)//6
    return str(len(b))+'.'+''.join(A[(v>>(6*i))&63] for i in range(k))
