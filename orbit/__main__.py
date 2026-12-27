"""Orbit3D local studio and headless entry points."""
import argparse
from pathlib import Path
import sys
import secrets
import json
import shutil
import os
from . import design, pipeline, providers, server


def main():
    cli=argparse.ArgumentParser(description="Orbit3D | Build a poseable character from one drawing.")
    cli.add_argument("--output", type=Path, default=Path(os.environ.get("ORBIT_OUTPUT","orbit-output")),
                     help="Parent folder for generated projects (default: orbit-output)")
    cmd=cli.add_subparsers(dest="command")
    studio=cmd.add_parser("studio",help="Open the local browser studio")
    studio.add_argument("--no-open",action="store_true")
    studio.add_argument("--port",type=int,default=0)
    cmd.add_parser("providers",help="Show installed CLIs and configured API adapters")
    cmd.add_parser("demo",help="Build the hand-authored courier without using AI")
    prompt=cmd.add_parser("prompt",help="Print the vision prompt for any assistant")
    prompt.add_argument("--review",type=Path,metavar="RECIPE")
    build=cmd.add_parser("build",help="Build an existing recipe locally, with no AI calls")
    build.add_argument("recipe",type=Path)
    build.add_argument("--image",type=Path)
    generate=cmd.add_parser("generate",help="Design, review, rig and render one character")
    generate.add_argument("image",type=Path)
    generate.add_argument("--provider",required=True,choices=[p["id"] for p in providers.providers()])
    generate.add_argument("--model",default="")
    generate.add_argument("--no-review",action="store_true")
    for opt in [build, generate]:
        opt.add_argument("--blend",action="store_true",help="Also save a Blender project")
    args=cli.parse_args()
    if not args.command or args.command=="studio":
        server.serve(args.output,getattr(args,"port",0),not getattr(args,"no_open",False))
        return
    if args.command=="providers":
        print(json.dumps(providers.providers(), indent=2))
        return
    if args.command=="prompt":
        print(design.correction(json.loads(args.review.read_text("utf-8-sig"))) if args.review else design.prompt())
        return
    if args.command=="demo":
        pipeline.demo(args.output/"demo")
        print((args.output/"demo"/"viewer.html").resolve())
        return
    location=args.output/secrets.token_hex(8)
    def progress(stage,n,msg):
        print(f"[{n}%] {msg}",flush=True)
    spec=None
    if args.command=="build":
        spec=json.loads(args.recipe.read_text("utf-8-sig"))
        if not isinstance(spec,dict):
            raise ValueError("Expected a JSON recipe object.")
        if not args.image:
            # A hex-only recipe needs no reference. Render its own front for comparison.
            if any(isinstance(c,list) for c in spec.get("palette",{}).values()):
                raise ValueError("Pass --image to sample source colors.")
            location.mkdir(parents=True)
            pipeline.assemble(location,spec)
            from . import render
            render.capture(location,True)
            result=pipeline.artifacts(location,spec.get("name"),[],"recipe",progress,args.blend,source_kind="render")
    if args.image:
        if args.image.stat().st_size>pipeline.MAX_FILE:
            raise ValueError("Image exceeds 16 MiB.")
        result=pipeline.run(location,args.image.read_bytes(),getattr(args,"provider","recipe"),
                            getattr(args,"model",""),not getattr(args,"no_review",False),
                            args.blend,recipe=spec,status=progress)
    for warning in result["warnings"]:
        print(warning,file=sys.stderr)
    print((location/"viewer.html").resolve())


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,providers.ProviderError) as error:
        sys.exit(str(error))
