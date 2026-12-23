import unittest
from timeline import speech_ranges, validate_cuts, remap_words

class TimelineTests(unittest.TestCase):
    def test_pause_removal(self):
        words=[{"start":1,"end":2},{"start":5,"end":6}]
        ranges=speech_ranges(words,8)
        self.assertEqual(len(ranges),2)
        self.assertLess(ranges[0][0],1)
        self.assertGreater(ranges[1][1],6)

    def test_no_speech_preserves_footage(self):
        self.assertEqual(speech_ranges([],10),[[0,10]])

    def test_out_of_bounds(self):
        with self.assertRaises(ValueError):
            validate_cuts([{"source":0,"start":0,"end":11}],[10])

    def test_partial_word_rejected(self):
        with self.assertRaises(ValueError):
            remap_words([{"start":1,"end":2}],[{"source":0,"start":1.5,"end":3}])

    def test_multisource_offset(self):
        cuts=[{"source":0,"start":0,"end":3},{"source":1,"start":2,"end":5}]
        words=remap_words([{"start":3,"end":4}],cuts,source=1)
        self.assertEqual(words,[{"start":4,"end":5}])

if __name__=="__main__":
    unittest.main()
