"""listen_check's NUMBER? gate must compare numbers (review 05 #2, 14 Dec 2026). Text fixtures, no audio, no Whisper.
Run: python3 tests/test_pipeline_numbers.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import listen_check as lc
fails = []
def case(script, heard, want_bad, label):
    bad, miss = lc.number_check(script, heard)
    if bad != want_bad: fails.append(f'{label}: script {script!r} heard {heard!r}: flagged={bad} {miss}, expected {want_bad}')
# the faults the review found
case("That's 31 times what it sold nine years before.", "That's thirteen times what it sold nine years before.", True, '31 heard as thirteen')
case("That's 31 times what it sold nine years before.", "That's times what it sold years before.", True, 'every number dropped')
case("In the year to January 2026, sales came to 215.9 billion dollars.", "In the year to January, sales came to two hundred billion dollars.", True, 'year and number dropped')
# right numbers, written either way
case("That's 31 times what it sold nine years before.", "That's thirty-one times what it sold 9 years before.", False, 'right, words')
case("That's 31 times what it sold nine years before.", "That's 31 times what it sold nine years before.", False, 'right, digits')
case("In the year to January 2026, sales came to 215.9 billion dollars.", "In the year to January twenty twenty-six, sales came to two hundred and fifteen point nine billion dollars.", False, 'year and decimal as words')
case("It began in 1993.", "It began in nineteen ninety-three.", False, 'year as words')
case("It began in 1993.", "It began in nineteen ninety-five.", True, 'wrong year as words')
case("It cost 176 billion dollars.", "It cost a hundred and seventy-six billion dollars.", False, '176 as words')
case("It cost 176 billion dollars.", "It cost seventy-six billion dollars.", True, '$76 for $176')
case("one of the many chips, 9 in all", "one of the many chips, nine in all", False, 'pronoun one ignored')
case("It rose to 100 dollars.", "It rose to a hundred dollars.", False, 'a hundred')
case("No numbers here at all.", "No numbers here at all.", False, 'no numbers')
# parser values
for words, digits in [('two thousand and six', '2006'), ('twenty sixteen', '2016'), ('five hundred', '500'), ('thirty one', '31'), ('nine', '9')]:
    if lc.words_to_digits(words) != digits: fails.append(f'words_to_digits({words!r}) = {lc.words_to_digits(words)!r}, expected {digits!r}')
print('\n'.join(fails) if fails else 'numbers test: all good'); sys.exit(1 if fails else 0)
