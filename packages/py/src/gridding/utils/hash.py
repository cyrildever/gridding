from hashlib import sha256


def hash(input: bytearray) -> bytearray:
    """
    Returns the SHA-256 digest

    :param input: The byte array to hash
    :return hashed: The byte array of the digest
    """
    h = sha256()
    h.update(input)
    return h.digest()


def string2bytearray(string: str, encoding="utf-8") -> bytearray:
    """
    Transforms the passed string to a byte array

    :param string: The input string to transform
    :param encoding: The encoding used in the string [default: utf-8]
    :return bytes: The byte array
    """
    return bytearray(str.encode(string, encoding))
