import unittest
from pathlib import Path
from unittest.mock import patch
from app import app

class DemoTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_voice_menu(self):
        reply = self.client.post('/voice')
        self.assertEqual(reply.status_code, 200)
        self.assertIn(b'<Gather', reply.data)

    def test_english_prompt(self):
        reply = self.client.post('/language', data={'Digits': '1'})
        self.assertIn(b'Please briefly describe', reply.data)

    def test_spanish_prompt(self):
        reply = self.client.post('/language', data={'Digits': '2'})
        self.assertIn(b'Por favor', reply.data)

    def test_reason_and_finish(self):
        reply = self.client.post('/reason?lang=en', data={'SpeechResult': 'I need a demo appointment'})
        self.assertIn(b'/finish?', reply.data)
        self.assertIn(b'fictional name', reply.data)
        # Avoid modifying the real output file during tests.
        with patch('app.DATA_DIR', Path('/tmp/carevo_test_output')):
            Path('/tmp/carevo_test_output').mkdir(exist_ok=True)
            reply = self.client.post('/finish?lang=en&reason=Demo%20appointment', data={'SpeechResult': 'Test Person'})
            self.assertIn(b'Your demo request has been saved', reply.data)

if __name__ == '__main__':
    unittest.main()
