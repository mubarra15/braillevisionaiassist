
# ==========================================================
# BRAILLEVISION AI
# BILINGUAL BRAILLE CONVERSION ENGINE
# English Grade 1 + Bangla
# Six Dot Braille + Unicode + Reverse Conversion
# Multi-cell Bangla Support
# ==========================================================

import unicodedata


# ==========================================================
# 1. ENGLISH GRADE 1 BRAILLE
# ==========================================================

ENGLISH_MAP = {
    "a": "1", "b": "12", "c": "14", "d": "145",
    "e": "15", "f": "124", "g": "1245", "h": "125",
    "i": "24", "j": "245", "k": "13", "l": "123",
    "m": "134", "n": "1345", "o": "135", "p": "1234",
    "q": "12345", "r": "1235", "s": "234", "t": "2345",
    "u": "136", "v": "1236", "w": "2456",
    "x": "1346", "y": "13456", "z": "1356",
    " ": "0"
}


# ==========================================================
# 2. ENGLISH NUMBERS
# ==========================================================

ENGLISH_NUMBERS = {
    "1": "1", "2": "12", "3": "14", "4": "145",
    "5": "15", "6": "124", "7": "1245", "8": "125",
    "9": "24", "0": "245"
}


# ==========================================================
# 3. ENGLISH PUNCTUATION
# ==========================================================

ENGLISH_PUNCTUATION = {
    ",": "2",
    ";": "23",
    ":": "25",
    ".": "256",
    "?": "236",
    "!": "235",
    "-": "36",
    "'": "3"
}

CAPITAL_SIGN = "6"
NUMBER_SIGN = "3456"


# ==========================================================
# 4. BANGLA BRAILLE MAPPING
# ==========================================================

# Independent vowels

BANGLA_VOWELS = {
    "অ": "1",
    "আ": "345",
    "ই": "24",
    "ঈ": "35",
    "উ": "136",
    "ঊ": "1256",
    "এ": "15",
    "ঐ": "34",
    "ও": "135",
    "ঔ": "246"
}


# Consonants

BANGLA_CONSONANTS = {
    "ক": "13",
    "খ": "1346",
    "গ": "1245",
    "ঘ": "126",
    "ঙ": "346",

    "চ": "14",
    "ছ": "16",
    "জ": "245",
    "ঝ": "1356",
    "ঞ": "25",

    "ট": "23456",
    "ঠ": "2456",
    "ড": "1246",
    "ঢ": "123456",
    "ণ": "3456",

    "ত": "2345",
    "থ": "1456",
    "দ": "145",
    "ধ": "2346",
    "ন": "1345",

    "প": "1234",
    "ফ": "124",
    "ব": "12",
    "ভ": "1236",
    "ম": "134",

    "য": "13456",
    "র": "1235",
    "ল": "123",

    "শ": "146",
    "ষ": "12346",
    "স": "234",
    "হ": "125",

    "ড়": "12456",
    "ঢ়": "12356",
    "য়": "26"
}


# Dependent vowel signs

BANGLA_VOWEL_SIGNS = {
    "া": "345",
    "ি": "24",
    "ী": "35",
    "ু": "136",
    "ূ": "1256",
    "ৃ": "5",
    "ে": "15",
    "ৈ": "34",
    "ো": "135",
    "ৌ": "246"
}


# Additional signs

BANGLA_SIGNS = {
    "ং": "56",
    "ঃ": "6",
    "ঁ": "3"
}


# Combined Bangla character map

BANGLA_MAP = {}

BANGLA_MAP.update(BANGLA_VOWELS)
BANGLA_MAP.update(BANGLA_CONSONANTS)
BANGLA_MAP.update(BANGLA_VOWEL_SIGNS)
BANGLA_MAP.update(BANGLA_SIGNS)


# Multi-cell Bangla characters

BANGLA_MULTI_CELL_MAP = {
    "ঋ": "5 1235",
    "ৎ": "5 2345"
}

BANGLA_MULTI_CELL_REVERSE = {
    "5 1235": "ঋ",
    "5 2345": "ৎ"
}


# ==========================================================
# 5. BANGLA NUMBERS
# ==========================================================

BANGLA_NUMBERS = {
    "১": "1",
    "২": "12",
    "৩": "14",
    "৪": "145",
    "৫": "15",
    "৬": "124",
    "৭": "1245",
    "৮": "125",
    "৯": "24",
    "০": "245"
}

BANGLA_NUMBER_SIGN = "3456"


# ==========================================================
# 6. DOTS TO BITS
# ==========================================================

def dots_to_bits(dots):

    if dots == "0":
        return "000000"

    if not dots or any(d not in "123456" for d in dots):
        raise ValueError("Invalid Braille dot pattern")

    if len(set(dots)) != len(dots):
        raise ValueError("Duplicate Braille dots")

    return "".join(
        "1" if str(i) in dots else "0"
        for i in range(1, 7)
    )


def bits_to_dots(bits):

    if len(bits) != 6 or any(b not in "01" for b in bits):
        raise ValueError("Braille pattern must contain six bits")

    if bits == "000000":
        return "0"

    return "".join(
        str(i + 1)
        for i, bit in enumerate(bits)
        if bit == "1"
    )


# ==========================================================
# 7. DOTS TO UNICODE BRAILLE
# ==========================================================

def dots_to_unicode(dots):

    bits = dots_to_bits(dots)

    value = sum(
        (1 << i)
        for i, bit in enumerate(bits)
        if bit == "1"
    )

    return chr(0x2800 + value)


def unicode_to_dots(character):

    if len(character) != 1:
        raise ValueError("Enter exactly one Braille character")

    value = ord(character) - 0x2800

    if not 0 <= value <= 63:
        raise ValueError("Invalid Unicode Braille character")

    bits = format(value, "06b")[::-1]

    return bits_to_dots(bits)


# ==========================================================
# 8. TEXT TO BRAILLE
# ==========================================================

def text_to_braille(text, language="en"):

    text = unicodedata.normalize("NFC", text)

    if language == "en":

        mapping = ENGLISH_MAP
        numbers = ENGLISH_NUMBERS
        number_sign = NUMBER_SIGN

    elif language == "bn":

        mapping = BANGLA_MAP
        numbers = BANGLA_NUMBERS
        number_sign = BANGLA_NUMBER_SIGN

    else:

        raise ValueError("Language must be 'en' or 'bn'")

    cells = []
    number_mode = False

    i = 0

    while i < len(text):

        char = text[i]

        # Multi-cell Bangla characters
        if language == "bn" and char in BANGLA_MULTI_CELL_MAP:

            cells.extend(
                BANGLA_MULTI_CELL_MAP[char].split()
            )

            i += 1
            continue

        # Numbers
        if char in numbers:

            if not number_mode:
                cells.append(number_sign)
                number_mode = True

            cells.append(numbers[char])

            i += 1
            continue

        number_mode = False

        # English uppercase
        if language == "en" and char.isupper():

            cells.append(CAPITAL_SIGN)

            char = char.lower()

        # English punctuation
        if language == "en" and char in ENGLISH_PUNCTUATION:

            cells.append(ENGLISH_PUNCTUATION[char])

            i += 1
            continue

        # Character lookup
        if char in mapping:

            cells.append(mapping[char])

            i += 1
            continue

        raise ValueError(f"Unsupported character: {char!r}")

    return " ".join(cells)


# ==========================================================
# 9. TEXT TO UNICODE BRAILLE
# ==========================================================

def text_to_unicode_braille(text, language="en"):

    pattern = text_to_braille(text, language)

    return "".join(
        dots_to_unicode(cell)
        for cell in pattern.split()
    )


# ==========================================================
# 10. BRAILLE TO TEXT
# ==========================================================

def braille_to_text(pattern, language="en"):

    if language == "en":

        mapping = ENGLISH_MAP
        numbers = ENGLISH_NUMBERS
        number_sign = NUMBER_SIGN

    elif language == "bn":

        mapping = BANGLA_MAP
        numbers = BANGLA_NUMBERS
        number_sign = BANGLA_NUMBER_SIGN

    else:

        raise ValueError("Language must be 'en' or 'bn'")

    reverse_map = {
        code: char
        for char, code in mapping.items()
    }

    reverse_numbers = {
        code: char
        for char, code in numbers.items()
    }

    if language == "en":

        reverse_map.update({
            code: char
            for char, code in ENGLISH_PUNCTUATION.items()
        })

    cells = pattern.split()

    result = []

    number_mode = False
    capital_next = False

    i = 0

    while i < len(cells):

        cell = cells[i]

        # Validate cell
        if cell != "0":
            dots_to_bits(cell)

        # --------------------------------------------------
        # Multi-cell Bangla decoding
        # --------------------------------------------------

        if language == "bn" and i + 1 < len(cells):

            pair = cell + " " + cells[i + 1]

            if pair in BANGLA_MULTI_CELL_REVERSE:

                result.append(
                    BANGLA_MULTI_CELL_REVERSE[pair]
                )

                i += 2
                continue

        # --------------------------------------------------
        # English capital sign
        # --------------------------------------------------

        if language == "en" and cell == CAPITAL_SIGN:

            capital_next = True

            i += 1
            continue

        # --------------------------------------------------
        # Number sign
        # --------------------------------------------------

        if cell == number_sign:

            number_mode = True

            i += 1
            continue

        # --------------------------------------------------
        # Space
        # --------------------------------------------------

        if cell == "0":

            result.append(" ")

            number_mode = False
            capital_next = False

            i += 1
            continue

        # --------------------------------------------------
        # Number decoding
        # --------------------------------------------------

        if number_mode and cell in reverse_numbers:

            result.append(reverse_numbers[cell])

            i += 1
            continue

        number_mode = False

        # --------------------------------------------------
        # Context-aware Bangla vowel signs
        # --------------------------------------------------

        char = None

        if language == "bn" and result:

            previous_char = result[-1]

            if previous_char in BANGLA_CONSONANTS:

                dependent_reverse = {
                    code: letter
                    for letter, code in BANGLA_VOWEL_SIGNS.items()
                }

                char = dependent_reverse.get(cell)

        # --------------------------------------------------
        # Normal character decoding
        # --------------------------------------------------

        if char is None:

            char = reverse_map.get(cell)

        if char is None:

            char = f"[{cell}]"

        # --------------------------------------------------
        # English capital handling
        # --------------------------------------------------

        if capital_next:

            if char.isalpha():
                char = char.upper()

            capital_next = False

        result.append(char)

        i += 1

    return "".join(result)


# ==========================================================
# 11. UNICODE BRAILLE TO TEXT
# ==========================================================

def unicode_braille_to_text(text, language="en"):

    patterns = []

    for character in text:

        if 0x2800 <= ord(character) <= 0x283F:

            patterns.append(
                unicode_to_dots(character)
            )

    return braille_to_text(
        " ".join(patterns),
        language
    )


# ==========================================================
# 12. TESTING
# ==========================================================

def run_tests():

    print("=" * 60)
    print("BRAILLEVISION AI - BRAILLE ENGINE TEST")
    print("=" * 60)

    # ------------------------------------------------------
    # ENGLISH TEST
    # ------------------------------------------------------

    english = "Hello"

    en_pattern = text_to_braille(english, "en")

    en_unicode = text_to_unicode_braille(
        english, "en"
    )

    en_decoded = braille_to_text(
        en_pattern, "en"
    )

    print("\nENGLISH TEST")

    print("Original:", english)
    print("Dots:", en_pattern)
    print("Unicode:", en_unicode)
    print("Decoded:", en_decoded)

    assert en_decoded == english

    # ------------------------------------------------------
    # ENGLISH ALPHABET TEST
    # ------------------------------------------------------

    alphabet = "abcdefghijklmnopqrstuvwxyz"

    alphabet_pattern = text_to_braille(
        alphabet, "en"
    )

    alphabet_decoded = braille_to_text(
        alphabet_pattern, "en"
    )

    print("\nALPHABET TEST")

    print("Original:", alphabet)
    print("Decoded:", alphabet_decoded)

    assert alphabet_decoded == alphabet

    # ------------------------------------------------------
    # CAPITAL TEST
    # ------------------------------------------------------

    capital_text = "HELLO"

    capital_pattern = text_to_braille(
        capital_text, "en"
    )

    capital_decoded = braille_to_text(
        capital_pattern, "en"
    )

    print("\nCAPITAL TEST")

    print("Original:", capital_text)
    print("Decoded:", capital_decoded)

    assert capital_decoded == capital_text

    # ------------------------------------------------------
    # ENGLISH NUMBER TEST
    # ------------------------------------------------------

    number_text = "1234567890"

    num_pattern = text_to_braille(
        number_text, "en"
    )

    num_decoded = braille_to_text(
        num_pattern, "en"
    )

    print("\nNUMBER TEST")

    print("Original:", number_text)
    print("Decoded:", num_decoded)

    assert num_decoded == number_text

    # ------------------------------------------------------
    # PUNCTUATION TEST
    # ------------------------------------------------------

    punctuation = ",;:.?!-'"

    punctuation_pattern = text_to_braille(
        punctuation, "en"
    )

    punctuation_decoded = braille_to_text(
        punctuation_pattern, "en"
    )

    print("\nPUNCTUATION TEST")

    print("Original:", punctuation)
    print("Decoded:", punctuation_decoded)

    assert punctuation_decoded == punctuation

    # ------------------------------------------------------
    # BANGLA BASIC TEST
    # ------------------------------------------------------

    bangla = "বাংলা"

    bn_pattern = text_to_braille(
        bangla, "bn"
    )

    bn_unicode = text_to_unicode_braille(
        bangla, "bn"
    )

    bn_decoded = braille_to_text(
        bn_pattern, "bn"
    )

    print("\nBANGLA BASIC TEST")

    print("Original:", bangla)
    print("Dots:", bn_pattern)
    print("Unicode:", bn_unicode)
    print("Decoded:", bn_decoded)

    assert bn_decoded == bangla

    # ------------------------------------------------------
    # BANGLA MULTI-CELL TEST
    # ------------------------------------------------------

    print("\nBANGLA MULTI-CELL TEST")

    for word in ["ঋ", "ৎ"]:

        pattern = text_to_braille(
            word, "bn"
        )

        decoded = braille_to_text(
            pattern, "bn"
        )

        print("Original:", word)
        print("Dots:", pattern)
        print("Decoded:", decoded)

        assert decoded == word

    # ------------------------------------------------------
    # BANGLA VOWEL SIGN TEST
    # ------------------------------------------------------

    print("\nBANGLA VOWEL SIGN TEST")

    for word in ["কা", "কি", "কী", "কু", "কৃ"]:

        pattern = text_to_braille(
            word, "bn"
        )

        decoded = braille_to_text(
            pattern, "bn"
        )

        print("Original:", word)
        print("Dots:", pattern)
        print("Decoded:", decoded)

        assert decoded == word

    # ------------------------------------------------------
    # UNICODE ROUND TRIP
    # ------------------------------------------------------

    unicode_text = text_to_unicode_braille(
        "Hello", "en"
    )

    unicode_decoded = unicode_braille_to_text(
        unicode_text, "en"
    )

    print("\nUNICODE TEST")

    print("Unicode:", unicode_text)
    print("Decoded:", unicode_decoded)

    assert unicode_decoded == "Hello"

    # ------------------------------------------------------
    # FINAL RESULT
    # ------------------------------------------------------

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":

    run_tests()
