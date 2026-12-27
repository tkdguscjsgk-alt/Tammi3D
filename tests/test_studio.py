"""Offline launch, artifact, geometry and adapter tests. No customer credentials or paid requests."""
from pathlib import Path
import json
import struct
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from unittest.mock import patch
from tammi3d import design, pipeline, providers, render, server
from tammi3d.sculpt import build

DRAWING = pipeline.EXAMPLES / "sprout.png"
RECIPE = json.loads((pipeline.EXAMPLES/"sprout.json").read_text("utf8"))


def header(p):
    with p.open("rb") as f:
        b=f.read(20)
        m,v,total,n,tag=struct.unpack("<4sIII4s",b)
        assert (m,v,total,tag)==(b"glTF",2,p.stat().st_size,b"JSON")
        return json.loads(f.read(n))


class Geometry(unittest.TestCase):
    def test_artifacts(self):
        with tempfile.TemporaryDirectory() as wd:
            folder = Path(wd)
            info = pipeline.demo(folder)
            g, v = header(folder/"character.glb"), header(folder/"character.vrm")
            self.assertEqual(info["stats"]["bones"],52)
            self.assertIn("VRMC_vrm", v["extensions"])
            self.assertNotIn("animations",v)
            self.assertGreater(len(g["animations"][0]["channels"]),4)
            self.assertIn("blinkLeft",v["extensions"]["VRMC_vrm"]["expressions"]["preset"])
            self.assertTrue(all((folder/f).is_file() for k,f in pipeline.FILES.items() if k not in ("blend","recipe")))
            self.assertEqual(info["sourceKind"],"image")
            import base64
            embedded=(folder/"pose.html").read_text("utf8").split('id="source" type="application/octet-stream">')[1].split('</script>')[0]
            self.assertEqual(base64.b64decode(embedded), (folder/"character.glb").read_bytes())

    def test_reject_non_geometry(self):
        with tempfile.TemporaryDirectory() as wd:
            for bad in ([1],["exec","head","ink","file"],["pipe","missing","ink",[]],
                        ["oval","hips","top",[0,0,0,1,1,float("nan")]]):
                with self.assertRaises(ValueError):
                    build({"body":{"face":True}, "parts":[bad]}, DRAWING,Path(wd)/"bad.glb")
            self.assertFalse((Path(wd)/"bad.glb").exists())

    def test_revision_does_not_mutate_input(self):
        changes={"replace":{"1":RECIPE["parts"][0]},"body":{"boots":.1},"remove":[0]}
        altered=design.patch(RECIPE,changes)
        self.assertEqual(altered["parts"][0],RECIPE["parts"][0])
        self.assertEqual(len(altered["parts"]),len(RECIPE["parts"])-1)
        self.assertNotEqual(altered["body"],RECIPE["body"])
        with self.assertRaises(ValueError):
            design.patch(RECIPE,{"remove":[-1]})

    def test_new_vision_project(self):
        calls=[]
        def respond(_,model,prompt,images):
            calls.append([p.name for p in images])
            return json.dumps(RECIPE) if len(images)==1 else '{"palette":{"hair":"79577e"}}'
        def preview(folder):
            render.view(folder)
            (folder/"four.png").write_bytes((pipeline.EXAMPLES/"pipra-four.png").read_bytes())
        with tempfile.TemporaryDirectory() as wd, patch.object(render,"capture",preview):
            folder=Path(wd)/"fixture"
            result=pipeline.run(folder,DRAWING.read_bytes(),"stub",ask=respond)
            self.assertTrue(result["reviewed"],result["warnings"])
            self.assertEqual(calls,[["source.png"],["source.png","four.png"]])
            self.assertEqual(json.loads((folder/"recipe.json").read_text("utf8"))["palette"]["hair"],"79577e")
            self.assertEqual(result["stats"]["bones"],52)

    def test_invalid_reply_is_never_a_demo(self):
        with tempfile.TemporaryDirectory() as wd:
            folder=Path(wd)/"no"
            with self.assertRaises(ValueError):
                pipeline.run(folder,DRAWING.read_bytes(),"stub",review=False,ask=lambda *a:"bad")
            self.assertFalse(folder.exists())


class Workshop(unittest.TestCase):
    def test_prepare_without_submitting_or_executing(self):
        from tammi3d.atelier import project
        from PIL import Image
        with tempfile.TemporaryDirectory() as wd, patch.object(project.subprocess, "Popen") as proc:
            folder=Path(wd)/"0192cfd012345678"
            status=project.prepare(folder,DRAWING.read_bytes())
            self.assertEqual(status["stage"],"prepared")
            self.assertTrue((folder/"reference"/"weave.py").is_file())
            self.assertTrue((folder/"AGENTS.md").is_file())
            self.assertEqual(list((folder/"design").iterdir()),[])
            with Image.open(folder/"source.png") as im:
                self.assertEqual(im.size,(1024,1536))
            with self.assertRaisesRegex(ValueError,"author design"):
                project.build(folder)
            proc.assert_not_called()
            self.assertFalse((folder/"result.json").exists())

    def test_saving_project_cannot_execute_design(self):
        from tammi3d.atelier import project
        with tempfile.TemporaryDirectory() as wd, patch.object(pipeline,"demo",return_value={}):
            mgr=server.Projects(wd)
            folder=Path(wd)/"937da834da23dd81"
            project.prepare(folder,DRAWING.read_bytes())
            (folder/"design"/"model.py").write_text("raise RuntimeError('do not import')",encoding="utf8")
            self.assertEqual(mgr.history()[0]["stage"],"prepared")
            (folder/"project.json").write_text("{",encoding="utf8")
            self.assertEqual(mgr.history(),[])

    def test_do_not_forward_credentials_when_provider_changes(self):
        with patch.dict("os.environ",{"ORBIT_API_KEY":"old-value",
            "TAMMI3D_BASE_URL":"https://example.invalid/v1"},clear=True):
            self.assertIsNone(providers.setting("API_KEY"))


class Interfaces(unittest.TestCase):
    def test_isolate_custom_credentials(self):
        with tempfile.TemporaryDirectory() as wd, patch.dict("os.environ",{
            "OPENAI_API_KEY":"example", "ORBIT_BASE_URL":"https://example.invalid/v1",
            "ORBIT_CUSTOM_MODEL":"vision"},clear=True), patch.object(providers,"post") as post:
            post.return_value={"choices":[{"message":{"content":"{}"}}]}
            providers.ask("custom","vision","check",[DRAWING])
            self.assertEqual(post.call_args.args[2],{})
            self.assertTrue(post.call_args.args[0].endswith("/v1/chat/completions"))
            with self.assertRaises(providers.ProviderError):
                providers.selection("custom","--model X")

    def test_server_guards(self):
        with tempfile.TemporaryDirectory() as wd, patch.object(pipeline,"demo",return_value={}):
            with server.server(wd) as host:
                t=threading.Thread(target=host.serve_forever,daemon=True)
                t.start()
                try:
                    url="http://"+host.authority
                    with urllib.request.urlopen(url) as r:
                        self.assertIn(b"<title>Tammi 3D",r.read(1024))
                    for route,headers,data in [
                        ("/api/jobs",{},b"{}"),
                        ("/api/config",{"Origin":"https://example.invalid"},None),
                        ("/files/demo/../../secret",{},None)]:
                        with self.assertRaises(urllib.error.HTTPError) as error:
                            urllib.request.urlopen(urllib.request.Request(url+route,headers=headers,data=data))
                        self.assertIn(error.exception.code,(403,404))
                finally:
                    host.shutdown()
                    t.join()


if __name__=="__main__":
    unittest.main()
