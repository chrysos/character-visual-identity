import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import automatico as a

class Automatico(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.folder=self.root/'rosto'
        self.folder.mkdir()
        self.plan=self.folder/'selecao.json'
        self.d=dict(escopo="rosto",destino="candidata.png",anexos=[])
        self.plan.write_text(json.dumps(self.d))

    def test_incomplete(self):
        with self.assertRaises(ValueError):a.run(self.root)
        self.assertFalse((self.folder/'plano.lock.json').exists())

    @patch.object(a,'check')
    def test_lock(self,check):
        self.assertEqual(a.run(self.root)['acao'],'gerar')
        self.assertEqual(check.call_count,2)
        self.plan.write_text(json.dumps(self.d)+' ')
        with self.assertRaisesRegex(ValueError,'diverge'):a.run(self.root)

    @patch.object(a,'check')
    def test_retroactive(self,check):
        (self.folder/'candidata.png').touch()
        with self.assertRaisesRegex(ValueError,'sem pré'):a.run(self.root)

    def test_stop(self):
        self.plan.unlink()
        self.assertEqual(a.run(self.root)['escopo'],'rosto')
