import copy
import json
import pathlib
import sys
import unittest
import tempfile
import wave

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from render import money, validate, audio_plan

EXAMPLE=pathlib.Path(__file__).resolve().parents[1]/'examples'/'mei-intro.json'


class ProjectContractTests(unittest.TestCase):
    def setUp(self):
        self.project=json.loads(EXAMPLE.read_text(encoding='utf-8'))

    def test_original_example_has_six_draft_scenes(self):
        self.assertEqual(len(validate(self.project)['scenes']),6)
        self.assertEqual(self.project['status'],'draft')

    def test_integer_cent_example_is_not_a_profit_promise(self):
        example=self.project['scenes'][3]
        self.assertEqual(money(example['receipts_cents']-example['expenses_cents']),'R$ 400,00')
        self.assertIn('saldo',example['narration'].lower())
        self.assertEqual(money(-105),'-R$ 1,05')

    def test_output_does_not_depend_on_prices_or_trial_rules(self):
        text=json.dumps(self.project,ensure_ascii=False).lower()
        for phrase in ('dias grátis','24,90','19,90','sem limite','lucro garantido'):
            self.assertNotIn(phrase,text)

    def test_arbitrary_urls_and_scripts_are_refused(self):
        for domain in ('https://example.com/a','file:///secrets','example.com/../x','javascript:alert(1)'):
            candidate=copy.deepcopy(self.project);candidate['brand']['url']=domain
            with self.assertRaises(ValueError):validate(candidate)

    def test_unreviewed_modes_and_empty_scenes_are_refused(self):
        for patch in ({'status':'approved'},{'schema_version':2},{'scenes':[]},{'scenes':[{}]*13}):
            candidate=copy.deepcopy(self.project);candidate.update(patch)
            with self.assertRaises(ValueError):validate(candidate)

    def test_bad_numeric_amounts_cannot_enter_example(self):
        for amount in (True,1.25,-1,100000001,'1000'):
            candidate=copy.deepcopy(self.project);candidate['scenes'][3]['receipts_cents']=amount
            with self.assertRaises(ValueError):validate(candidate)

    def test_unknown_scene_and_arbitrary_video_settings_are_refused(self):
        candidate=copy.deepcopy(self.project);candidate['scenes'][0]['kind']='external-plugin'
        with self.assertRaises(ValueError):validate(candidate)
        candidate=copy.deepcopy(self.project);candidate['video']['fps']=240
        with self.assertRaises(ValueError):validate(candidate)

    def test_invalid_colors_and_excessive_text_are_refused(self):
        candidate=copy.deepcopy(self.project);candidate['brand']['green']='red;script'
        with self.assertRaises(ValueError):validate(candidate)
        candidate=copy.deepcopy(self.project);candidate['scenes'][0]['narration']='x'*501
        with self.assertRaises(ValueError):validate(candidate)

    def test_long_narration_extends_scene_instead_of_cutting_speech(self):
        with tempfile.TemporaryDirectory() as directory:
            path=pathlib.Path(directory)/'scene-01.wav'
            with wave.open(str(path),'wb') as output:
                output.setnchannels(1);output.setsampwidth(2);output.setframerate(22050)
                output.writeframes(b'\x00'*(22050*6*2))
            params,plan=audio_plan(pathlib.Path(directory),1)
            self.assertEqual(params[:3],(1,2,22050))
            self.assertGreaterEqual(plan[0][1]/24,6.65)

    def test_unreviewed_audio_format_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            with wave.open(str(pathlib.Path(directory)/'scene-01.wav'),'wb') as output:
                output.setnchannels(2);output.setsampwidth(2);output.setframerate(22050)
                output.writeframes(b'\x00'*(22050*4))
            with self.assertRaises(ValueError):audio_plan(pathlib.Path(directory),1)


if __name__=='__main__': unittest.main()
