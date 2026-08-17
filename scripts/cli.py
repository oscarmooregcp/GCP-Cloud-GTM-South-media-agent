import json
from agent.agent import CloudMediaStudioAgent

def run_cli():
    print("=========================================================")
    print("   Google Cloud Media Studio Agent (CLI)                ")
    print("=========================================================")
    
    agent = CloudMediaStudioAgent()
    agent.set_up()
    
    demographic = input("Target Demographic [Asian couple in 50s]: ") or "Asian couple in their 50s with adult children"
    activity = input("Activity/Scenario [Raking autumn leaves]: ") or "Raking autumn leaves together in suburban front yard"
    aspect_ratio = input("Aspect Ratio (1:1, 4:5, 16:9, 9:16) [1:1]: ") or "1:1"
    
    print("\n[Step 1] Synthesizing 5-Part Prompt Framework with Gemini 3.6 Flash...")
    expanded_prompt = agent.query("expand_prompt", {
        "demographic": demographic,
        "activity": activity,
        "channels": ["MMS", "Paid Social", "Email"]
    })
    print("\nExpanded Prompt Framework JSON:")
    print(json.dumps(expanded_prompt, indent=2))
    
    print("\n[Step 2] Generating image variants with Imagen 4 Ultra...")
    variants = agent.query("generate", {
        "expanded_prompt": expanded_prompt,
        "aspect_ratio": aspect_ratio,
        "num_samples": 2
    })
    print(f"Generated {len(variants)} image variants.")
    
    print("\n[Step 3] Running Multimodal Vision Quality Control with Gemini 3.6 Flash...")
    for idx, v in enumerate(variants):
        qc_result = agent.query("vision_qc", {"b64_image_data": v["b64_data"]})
        print(f"\n--- Variant {idx+1} QC Report ---")
        print(f"Badge: {qc_result.get('badge')} | Score: {qc_result.get('score')}%")
        print(f"Defects: {qc_result.get('defects')}")
        print(f"Suggested 1-Click Fixes: {qc_result.get('recommended_actions')}")
        
    print("\n[Step 4] Packaging campaign assets for multi-channel export...")
    export_pkg = agent.query("export", {
        "image_variants": variants,
        "channels": ["MMS", "Paid Social", "Email"]
    })
    print(f"\n✅ Export package created successfully: {export_pkg.get('filename')} ({export_pkg.get('size_bytes')} bytes)")

if __name__ == "__main__":
    run_cli()
