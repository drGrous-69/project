import hashlib
from functools import reduce

M = 0xFFFFFFFF  # 32-битная маска


# TODO 1: циклический сдвиг влево
def rotl32(x, shift):
    return ((x << shift) | (x >> (32 - shift))) & M


# TODO 2: дополнение и нарезка на блоки по 512 бит
def padding(msg):
    data = 0
    for ch in msg:
        data = (data << 8) | ord(ch)
    msg_len_bits = 8 * len(msg)

    data = (data << 1) | 1                       # бит '1'
    total_bits = msg_len_bits + 1
    zero_bits = (448 - total_bits) % 512
    data <<= zero_bits                           # нули
    data = (data << 64) | msg_len_bits           # длина (64 бита)
    total_bits += zero_bits + 64

    mask512 = (1 << 512) - 1
    for idx in range(total_bits // 512 - 1, -1, -1):
        yield (data >> (idx * 512)) & mask512


# TODO 3: 80 раундовых слов
def genW(x):
    W = [0] * 80
    for i in range(80):
        if i < 16:
            W[i] = (x >> (32 * (15 - i))) & M
        else:
            W[i] = rotl32(W[i-3] ^ W[i-8] ^ W[i-14] ^ W[i-16], 1)

    def makeGenerator(j):
        return W[j]
    return makeGenerator


def makeHashStr(H):
    res = hex(reduce(lambda a, b: (a << 32) | b, H, 0))[2:]
    return res if len(res) == 40 else '0' * (40 - len(res)) + res


def sha1(message):
    H = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
    for x in padding(message):
        W = genW(x)
        A, B, C, D, E = H
        for j in range(80):
            # TODO 4a: выбор f, K и обновление A..E
            if j < 20:
                f, K = (B & C) | ((~B & M) & D), 0x5A827999
            elif j < 40:
                f, K = B ^ C ^ D, 0x6ED9EBA1
            elif j < 60:
                f, K = (B & C) | (B & D) | (C & D), 0x8F1BBCDC
            else:
                f, K = B ^ C ^ D, 0xCA62C1D6
            temp = (rotl32(A, 5) + f + E + K + W(j)) & M
            A, B, C, D, E = temp, A, rotl32(B, 30), C, D
        # TODO 4b: сложение по mod 2^32
        H = [(h + v) & M for h, v in zip(H, (A, B, C, D, E))]
    return makeHashStr(H)


if __name__ == "__main__":
    tests = ["", "abc", "a" * 55, "a" * 56, "a" * 64,
             "Hello, World!",
             "The quick brown fox jumps over the lazy dog",
             "x" * 200]
    for t in tests:
        got = sha1(t)
        ref = hashlib.sha1(t.encode("ascii")).hexdigest()
        status = "[OK]  " if got == ref else "[FAIL]"
        print(status + " len=" + str(len(t)) + " " + got)

    print("\nЛавинный эффект:")
    h1, h2 = sha1("abc"), sha1("abb")
    diff = bin(int(h1, 16) ^ int(h2, 16)).count("1")
    print("abc -> " + h1)
    print("abb -> " + h2)
    print("Изменилось битов: " + str(diff) + " из 160 (" + str(diff * 100 / 160) + "%)")
