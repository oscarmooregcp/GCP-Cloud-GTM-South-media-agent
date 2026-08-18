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
        "id": "marriott-classic-primary",
        "name": "Marriott International Classic Primary",
        "description": "Official Brand Standard: Marriott Tart Cherry (#B41F3A), Deep Maroon (#861F41), Luxury Charcoal (#1C1C1C), Marriott Gold (#C29B38), Linen Beige (#F5F2EB)",
        "is_system": True,
        "hex_colors": ["#B41F3A", "#861F41", "#1C1C1C", "#C29B38", "#F5F2EB"],
        "guideline_notes": "Official Marriott International corporate standard. 50% Marriott Tart Cherry (#B41F3A) primary brand anchor, 25% Deep Maroon (#861F41) rich foundation, 15% Linen Beige (#F5F2EB) warm background light, 10% Marriott Gold (#C29B38) refined highlight. Warm welcoming hospitality ambiance with soft natural window illumination.",
        "guidelines_file_name": "Marriott_International_Brand_Standards.pdf",
        "reference_image": ""
    },
    {
        "id": "marriott-bonvoy-tangerine",
        "name": "Marriott Bonvoy Global Travel",
        "description": "Wanderlust & Loyalty: Bonvoy Tangerine (#FF9662), Tart Cherry (#B41F3A), Onyx Black (#1C1C1C), Deep Orange (#E35205), Pure White (#FFFFFF)",
        "is_system": True,
        "hex_colors": ["#FF9662", "#B41F3A", "#1C1C1C", "#E35205", "#FFFFFF"],
        "guideline_notes": "Marriott Bonvoy global loyalty and travel lifestyle palette. Vibrant travel moments, dynamic wanderlust experiences, sun-drenched resort scenes, and high-contrast hospitality elegance.",
        "guidelines_file_name": "Marriott_Bonvoy_Lifestyle_Guide.txt",
        "reference_image": ""
    },
    {
        "id": "marriott-luxury-edition",
        "name": "The Luxury Collection & St. Regis",
        "description": "Ultra-Luxury Elegance: Onyx Black (#1C1C1C), Champagne Gold (#C29B38), Deep Maroon (#861F41), Imperial Brass (#D4AF37), Pure White (#FFFFFF)",
        "is_system": True,
        "hex_colors": ["#1C1C1C", "#C29B38", "#861F41", "#D4AF37", "#FFFFFF"],
        "guideline_notes": "Ultra-luxury hotel & resort aesthetic. Directional warm chandelier lighting, rich marble and velvet textures, deep dramatic chiaroscuro shadows, and refined presidential suite luxury.",
        "guidelines_file_name": "Luxury_Collection_Brand_Book.txt",
        "reference_image": ""
    },
    {
        "id": "marriott-oceanfront-resort",
        "name": "JW Marriott & Coastal Resorts",
        "description": "Serene Coastal Wellness: Coastal Teal (#00778B), Tart Cherry (#B41F3A), Architectural Slate (#717275), Warm Tangerine (#FF9662), Sand Dunes (#F5F2EB)",
        "is_system": True,
        "hex_colors": ["#00778B", "#B41F3A", "#717275", "#FF9662", "#F5F2EB"],
        "guideline_notes": "Tropical oceanfront luxury and wellness resort aesthetic. Crystal-clear infinity pools, panoramic ocean views, golden hour sun loungers, and organic teak wood textures.",
        "guidelines_file_name": "JW_Marriott_Resort_Standards.txt",
        "reference_image": ""
    },
    {
        "id": "marriott-modern-business",
        "name": "Courtyard & AC Hotels Modern Urban",
        "description": "Executive Urban Modern: Steel Blue (#51748B), Tart Cherry (#B41F3A), Slate Gray (#717275), Deep Charcoal (#2B2D42), Crisp White (#F8FAFC)",
        "is_system": True,
        "hex_colors": ["#51748B", "#B41F3A", "#717275", "#2B2D42", "#F8FAFC"],
        "guideline_notes": "Modern urban business traveler and boutique design aesthetic. High-ceiling lobby atriums, architectural natural daylight, smart-casual attire, and sleek collaborative lounge spaces.",
        "guidelines_file_name": "Courtyard_AC_Urban_Guide.txt",
        "reference_image": ""
    }
]

DEFAULT_PALETTE_ID = "marriott-classic-primary"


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
