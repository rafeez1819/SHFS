"""DNA encoding for SHFS evidence: 2-bit A=00 C=01 G=10 T=11.
No cartridge, no key in code/README. Evidence hash -> DNA sequence."""
MAP="ACGT"
def encode(data: bytes) -> str:
    return "".join(MAP[(b>>s)&3] for b in data for s in (6,4,2,0))
def decode(seq: str) -> bytes:
    out=bytearray()
    for i in range(0,len(seq),4):
        v=0
        for ch in seq[i:i+4]: v=(v<<2)|MAP.index(ch)
        out.append(v)
    return bytes(out)
