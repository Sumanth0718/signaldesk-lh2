import unittest
from agent import cap,domain,sync,judge
from unittest.mock import patch

class Tests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(domain('HTTPS://WWW.Stripe.com/'),'stripe.com')
        for x in ('127.0.0.1','localhost','user@abc.com','x.org/path','fake.com:90'):
            with self.assertRaises(ValueError): domain(x)
    def test_limits(self):
        self.assertEqual([cap([dict(kind=k) for k in ['Product','Pricing','Integration'][:i]]) for i in range(4)],[20,45,65,85])
    def test_reordered_rows(self):
        calls=[]
        def api(path,data=None):
            if data: calls.append(data)
            return {'values':[['Other','other.org'],['Test','test.org']]}
        sync(api,{'test.org':dict(fit='Review',confidence=0,reason='=1',question='?',signals=[],checked='today')})
        self.assertEqual(calls[0]['data'][0]['range'],'Sheet1!C3:H3')
        self.assertEqual(calls[0]['valueInputOption'],'RAW')
    @patch('agent.requests.post')
    def test_bad_citation(self,m):
        m.return_value.json.return_value={'message':{'content':'{"evidence":[45]}'}}
        with self.assertRaises(ValueError): judge('abc.org',[dict(kind='Product',id=1,text='sample')])
