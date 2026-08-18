import os
import json
import logging
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger("palettes")

PALETTES_STORAGE_PATH = os.getenv(
    "PALETTES_STORAGE_PATH",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "palettes.json")
)

SYSTEM_PALETTES: List[Dict[str, Any]] = [
    {
        "id": "carnival-corp-primary",
        "name": "Carnival Corporation Official Primary",
        "description": "Carnival Official Brand Colors: Carnival Red (#E03A3E), Carnival Blue (#005A9C), Black (#000000), Caribbean Turquoise (#00A3E0), Pure White (#FFFFFF)",
        "is_system": True,
        "hex_colors": ["#E03A3E", "#005A9C", "#000000", "#00A3E0", "#FFFFFF"],
        "guideline_notes": "Official Carnival Corporation & plc brand standard. 50% Carnival Blue (#005A9C) nautical anchor, 30% Carnival Red (#E03A3E) bold signature funnel and accents, 10% Caribbean Turquoise (#00A3E0) water glow, 10% Pure White (#FFFFFF) crisp trim. Maintain >=4.5:1 WCAG AA contrast against Black (#000000) typography. Sunlit maritime atmosphere with sparkling ocean specular catchlights.",
        "guidelines_file_name": "Carnival_Corporation_Brand_Guide.pdf",
        "reference_image": ""
    },
    {
        "id": "carnival-fun-ship",
        "name": "Carnival Caribbean Fun Ship",
        "description": "High-Energy Vacation: Carnival Red (#E03A3E), Carnival Blue (#005A9C), Caribbean Turquoise (#00A3E0), Sunburst Gold (#FFB81C), Pure White (#FFFFFF)",
        "is_system": True,
        "hex_colors": ["#E03A3E", "#005A9C", "#00A3E0", "#FFB81C", "#FFFFFF"],
        "guideline_notes": "High-energy cruise vacation and Lido deck experience. Sunburst gold pool illumination, turquoise Caribbean waters, and signature Carnival Red funnels. Warm, joyful natural smiles, vacation excitement, and vivid tropical contrast.",
        "guidelines_file_name": "Carnival_Fun_Ship_Playbook.txt",
        "reference_image": ""
    },
    {
        "id": "carnival-sunset-ocean",
        "name": "Ocean Horizon & Sunset Cruise",
        "description": "Romantic Maritime Dusk: Carnival Blue (#005A9C), Carnival Red (#E03A3E), Golden Amber (#F28C38), Sunbeam Yellow (#FFE66D), Deep Ocean Navy (#0B2545)",
        "is_system": True,
        "hex_colors": ["#005A9C", "#E03A3E", "#F28C38", "#FFE66D", "#0B2545"],
        "guideline_notes": "Golden hour and twilight on the high seas. Warm sunset amber highlights on stateroom balconies and open decks, fading into deep navy ocean swells with subtle red horizon glows.",
        "guidelines_file_name": "Carnival_Ocean_Sunset_Standards.txt",
        "reference_image": ""
    },
    {
        "id": "carnival-lido-gala",
        "name": "Carnival Evening Gala & Nightlife",
        "description": "Sophisticated Nightlife: Carnival Blue (#005A9C), Carnival Red (#E03A3E), Formal Black (#000000), Champagne Gold (#D4AF37), Pure White (#F8F9FA)",
        "is_system": True,
        "hex_colors": ["#005A9C", "#E03A3E", "#000000", "#D4AF37", "#F8F9FA"],
        "guideline_notes": "Evening formal night, specialty dining, cocktail lounges, and atrium theater entertainment. Rich dramatic shadows with warm ambient tungsten and gold chandelier highlights.",
        "guidelines_file_name": "Carnival_Gala_Dining_Guide.txt",
        "reference_image": ""
    },
    {
        "id": "carnival-island-excursion",
        "name": "Tropical Shore Excursion",
        "description": "Island Adventure: Caribbean Turquoise (#00A3E0), Carnival Blue (#005A9C), Carnival Red (#E03A3E), Island Emerald (#2EC4B6), White Coral Sand (#F4EBD9)",
        "is_system": True,
        "hex_colors": ["#00A3E0", "#005A9C", "#E03A3E", "#2EC4B6", "#F4EBD9"],
        "guideline_notes": "Tropical beach and island excursion aesthetic. Pristine white coral sand, vibrant emerald coastal foliage, and crystal-clear turquoise waters with cheerful resort excursion gear.",
        "guidelines_file_name": "Carnival_Shore_Excursions_Guide.txt",
        "reference_image": ""
    }
]

DEFAULT_PALETTE_ID = "carnival-corp-primary"


class PaletteManager:
    def __init__(self, storage_path: str = PALETTES_STORAGE_PATH):
        self.storage_path = storage_path
        self._ensure_storage_directory()

    def _ensure_storage_directory(self):
        dir_path = os.path.dirname(self.storage_path)
        if dir_path and not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
            except Exception as e:
                logger.warning(f"Could not create storage directory {dir_path}: {e}")

    def _slugify(self, text: str) -> str:
        s = re.sub(r"[^\w\s-]", "", text).strip().lower()
        return re.sub(r"[-\s]+", "-", s) or "custom-palette"

    def load_data(self) -> Dict[str, Any]:
        """Loads palettes and active default from disk, creating default state if missing."""
        if not os.path.exists(self.storage_path):
            initial_data = {
                "default_palette_id": DEFAULT_PALETTE_ID,
                "custom_palettes": []
            }
            self.save_data(initial_data)
            return {
                "default_palette_id": DEFAULT_PALETTE_ID,
                "palettes": list(SYSTEM_PALETTES)
            }

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            default_id = data.get("default_palette_id", DEFAULT_PALETTE_ID)
            custom_palettes = data.get("custom_palettes", [])

            # Merge system palettes + custom palettes
            combined = list(SYSTEM_PALETTES)
            for cp in custom_palettes:
                cp["is_system"] = False
                combined.append(cp)

            # Ensure valid default_id
            all_ids = {p["id"] for p in combined}
            if default_id not in all_ids:
                default_id = DEFAULT_PALETTE_ID

            return {
                "default_palette_id": default_id,
                "palettes": combined
            }
        except Exception as e:
            logger.error(f"Error reading palettes storage at {self.storage_path}: {e}")
            return {
                "default_palette_id": DEFAULT_PALETTE_ID,
                "palettes": list(SYSTEM_PALETTES)
            }

    def save_data(self, data: Dict[str, Any]) -> bool:
        """Writes data to storage file atomically."""
        try:
            self._ensure_storage_directory()
            temp_path = f"{self.storage_path}.tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(temp_path, self.storage_path)
            return True
        except Exception as e:
            logger.error(f"Error saving palettes storage at {self.storage_path}: {e}")
            return False

    def get_palettes_payload(self) -> Dict[str, Any]:
        """Returns the full dictionary of palettes and current default."""
        return self.load_data()

    def save_palette(self, palette_dict: Dict[str, Any], overwrite_id: Optional[str] = None) -> Dict[str, Any]:
        """Saves a new custom palette/guideline or updates an existing custom palette."""
        data = self.load_data()
        custom_palettes = [p for p in data["palettes"] if not p.get("is_system", False)]
        default_id = data["default_palette_id"]

        name = palette_dict.get("name", "").strip() or "Untitled Brand Guideline"
        target_id = overwrite_id

        # Normalize hex_colors
        raw_colors = palette_dict.get("hex_colors", [])
        clean_colors = []
        for c in raw_colors:
            c_str = str(c).strip().upper()
            if not c_str.startswith("#"):
                c_str = f"#{c_str}"
            if re.match(r"^#[0-9A-F]{6}$", c_str):
                clean_colors.append(c_str)
        
        while len(clean_colors) < 5:
            clean_colors.append("#231F20")
        clean_colors = clean_colors[:5]

        # If overwriting existing custom palette
        existing_idx = None
        if target_id:
            for idx, p in enumerate(custom_palettes):
                if p["id"] == target_id:
                    existing_idx = idx
                    break

        if existing_idx is not None:
            # Update existing custom palette
            updated_palette = {
                **palette_dict,
                "id": target_id,
                "name": name,
                "hex_colors": clean_colors,
                "is_system": False
            }
            custom_palettes[existing_idx] = updated_palette
            saved_id = target_id
        else:
            # Generate new unique id
            base_id = self._slugify(name)
            candidate_id = base_id
            existing_all_ids = {p["id"] for p in SYSTEM_PALETTES} | {p["id"] for p in custom_palettes}
            counter = 1
            while candidate_id in existing_all_ids:
                candidate_id = f"{base_id}-{counter}"
                counter += 1

            new_palette = {
                **palette_dict,
                "id": candidate_id,
                "name": name,
                "hex_colors": clean_colors,
                "is_system": False
            }
            custom_palettes.append(new_palette)
            saved_id = candidate_id

        disk_data = {
            "default_palette_id": default_id,
            "custom_palettes": custom_palettes
        }
        self.save_data(disk_data)

        res = self.load_data()
        res["saved_palette_id"] = saved_id
        return res

    def set_default(self, palette_id: str) -> Dict[str, Any]:
        """Sets the specified palette id as active default."""
        data = self.load_data()
        all_ids = {p["id"] for p in data["palettes"]}
        if palette_id not in all_ids:
            palette_id = DEFAULT_PALETTE_ID

        custom_palettes = [p for p in data["palettes"] if not p.get("is_system", False)]
        disk_data = {
            "default_palette_id": palette_id,
            "custom_palettes": custom_palettes
        }
        self.save_data(disk_data)
        return self.load_data()

    def delete_palette(self, palette_id: str) -> Dict[str, Any]:
        """Deletes a custom palette (system palettes cannot be deleted)."""
        data = self.load_data()
        custom_palettes = [p for p in data["palettes"] if not p.get("is_system", False)]
        default_id = data["default_palette_id"]

        updated_custom = [p for p in custom_palettes if p["id"] != palette_id]

        if default_id == palette_id:
            default_id = DEFAULT_PALETTE_ID

        disk_data = {
            "default_palette_id": default_id,
            "custom_palettes": updated_custom
        }
        self.save_data(disk_data)
        return self.load_data()

    def parse_guidelines_text(self, text: str, filename: str = "") -> Dict[str, Any]:
        """Extracts hex codes, style rules, and suggested name from uploaded guideline text/markdown."""
        # Find all 6-character hex color codes
        hex_matches = re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text)
        clean_hexes = []
        for h in hex_matches:
            h_upper = h.upper()
            if len(h_upper) == 4:
                # Expand #RGB to #RRGGBB
                h_upper = f"#{h_upper[1]*2}{h_upper[2]*2}{h_upper[3]*2}"
            if h_upper not in clean_hexes:
                clean_hexes.append(h_upper)

        # If no hex found, provide standard fallback
        if not clean_hexes:
            clean_hexes = ["#F47B20", "#07AEC7", "#FFC019", "#00353E", "#231F20"]
        while len(clean_hexes) < 5:
            clean_hexes.append("#231F20")
        clean_hexes = clean_hexes[:5]

        # Extract title or filename as suggested name
        suggested_name = ""
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for line in lines[:5]:
            if line.startswith("#"):
                suggested_name = re.sub(r"^#+\s*", "", line).strip()
                break
        
        if not suggested_name:
            if filename:
                suggested_name = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").title()
            else:
                suggested_name = "Uploaded Brand Guideline"

        # Summary of notes
        snippet = " ".join(lines[:6])
        if len(snippet) > 200:
            snippet = snippet[:197] + "..."

        return {
            "name": suggested_name,
            "description": f"Imported from {filename or 'guidelines text'}: {', '.join(clean_hexes)}",
            "hex_colors": clean_hexes,
            "guideline_notes": text[:1500] if len(text) > 1500 else text,
            "guidelines_file_name": filename or "uploaded_guidelines.txt"
        }


palette_manager = PaletteManager()
