import os
import json
import logging
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger("personas")

PERSONAS_STORAGE_PATH = os.getenv(
    "PERSONAS_STORAGE_PATH",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "personas.json")
)

SYSTEM_PERSONAS: List[Dict[str, Any]] = [
    {
        "id": "aven-penthouse-retreat",
        "name": "Aven Penthouse Suite Sanctuary (Age 32–50)",
        "description": "High-value luxury guests enjoying an upgraded penthouse terrace overlooking panoramic coastal views, sipping champagne at golden hour.",
        "is_system": True,
        "demographic": "Sophisticated couple in their 30s/40s enjoying a high-tier penthouse suite upgrade",
        "activity": "Relaxing on a private teak terrace overlooking panoramic ocean horizon at golden hour, holding crystal champagne flutes, wearing elegant linen resort attire, warm natural sunlight reflecting across infinity pool and limestone architecture, genuine intimate smiles.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#E5DAC9", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Penthouse_Retreat_2026",
            "Demographic": "High-Net-Worth Travelers",
            "Product": "Luxury Suite Upgrades"
        }
    },
    {
        "id": "aven-curated-gastronomy",
        "name": "Bespoke Culinary & Sommelier Tasting (Age 35–55)",
        "description": "Couple experiencing an exclusive farm-to-table tasting menu paired with vintage cellar selections in an architectural private dining room.",
        "is_system": True,
        "demographic": "Discerning luxury travelers enjoying exclusive dining experiences",
        "activity": "Seated at an intimate architectural private dining table, master sommelier presenting rare vintage wine pairing, artisan plated gastronomy with edible botanicals, warm candlelit illumination, rich dark charcoal textures, radiant shared laughter.",
        "hex_colors": ["#6B1D2F", "#A85D3B", "#2D2C2C", "#D4AF37", "#F5F1E8"],
        "tags": {
            "Seasonality": "Autumn/Winter 2026",
            "Campaign": "Aven_Culinary_Retailing",
            "Demographic": "Gastronomy Aficionados",
            "Product": "Ancillary Dining Experiences"
        }
    },
    {
        "id": "aven-wellness-cabana",
        "name": "Private Cabana & Holistic Spa Sanctuary (Age 28–48)",
        "description": "Guests unwinding in an exclusive poolside private cabana with plush linen loungers, tropical botanicals, and bespoke spa amenities.",
        "is_system": True,
        "demographic": "Wellness-focused luxury resort travelers in late 20s to 40s",
        "activity": "Lounging comfortably inside an open-air private wooden cabana with flowing linen curtains, enjoying artisanal botanical wellness refreshments, soft dappled morning sunlight filtering through palm leaves, serene expressions.",
        "hex_colors": ["#ED6E48", "#1D3557", "#5C6B52", "#F5F1E8", "#FFFFFF"],
        "tags": {
            "Seasonality": "Spring/Summer 2026",
            "Campaign": "Aven_Wellness_Oasis",
            "Demographic": "Couples & Spa Enthusiasts",
            "Product": "Cabana & Spa Ancillaries"
        }
    },
    {
        "id": "aven-modern-hotelier",
        "name": "Tech-Forward Hotelier & Experience Host (Age 30–45)",
        "description": "Hospitality leader or guest experience ambassador greeting arriving guests with a sleek digital tablet in an airy, sunlit architectural lobby.",
        "is_system": True,
        "demographic": "Modern hospitality professional and tech-forward hotelier team",
        "activity": "Standing warmly in a sunlit boutique hotel lobby with soaring ceilings and terracotta design accents, holding a sleek digital tablet with Aven SynXis interface, delivering warm personalized check-in service to welcoming guests.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Modern_Hotelier_2026",
            "Demographic": "Hospitality Leaders & Hosts",
            "Product": "Aven SynXis Commerce Platform"
        }
    },
    {
        "id": "aven-yacht-excursion",
        "name": "VIP Private Yacht & Coastal Excursion (Age 30–55)",
        "description": "Guests embarking on an exclusive coastal yacht charter arranged through the property concierge for an unforgettable sunset cruise.",
        "is_system": True,
        "demographic": "Adventure-seeking luxury guests and couples",
        "activity": "Standing on the teak deck of a luxury catamaran cruising along scenic coastal cliffs at sunset, holding chilled beverages with sea breeze in hair, golden hour reflections sparkling across the water, candid joyful conversation.",
        "hex_colors": ["#1D3557", "#ED6E48", "#E5DAC9", "#2D2C2C", "#FFFFFF"],
        "tags": {
            "Seasonality": "Summer/Fall 2026",
            "Campaign": "Aven_Curated_Excursions",
            "Demographic": "Experiential Luxury Travelers",
            "Product": "Bespoke Excursion Retailing"
        }
    }
]

DEFAULT_PERSONA_ID = "aven-penthouse-retreat"


class PersonaManager:
    def __init__(self, storage_path: str = PERSONAS_STORAGE_PATH):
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
        return re.sub(r"[-\s]+", "-", s) or "custom-persona"

    def load_data(self) -> Dict[str, Any]:
        """Loads personas and active default from disk, creating default state if missing."""
        if not os.path.exists(self.storage_path):
            initial_data = {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "custom_personas": []
            }
            self.save_data(initial_data)
            return {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "personas": list(SYSTEM_PERSONAS)
            }

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            default_id = data.get("default_persona_id", DEFAULT_PERSONA_ID)
            custom_personas = data.get("custom_personas", [])

            # Merge system personas + custom personas
            combined = list(SYSTEM_PERSONAS)
            for cp in custom_personas:
                cp["is_system"] = False
                combined.append(cp)

            # Ensure valid default_id
            all_ids = {p["id"] for p in combined}
            if default_id not in all_ids:
                default_id = DEFAULT_PERSONA_ID

            return {
                "default_persona_id": default_id,
                "personas": combined
            }
        except Exception as e:
            logger.error(f"Error reading personas storage at {self.storage_path}: {e}")
            return {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "personas": list(SYSTEM_PERSONAS)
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
            logger.error(f"Error saving personas storage at {self.storage_path}: {e}")
            return False

    def get_personas_payload(self) -> Dict[str, Any]:
        """Returns the full dictionary of personas and current default."""
        return self.load_data()

    def save_persona(self, persona_dict: Dict[str, Any], overwrite_id: Optional[str] = None) -> Dict[str, Any]:
        """Saves a new custom persona or updates an existing custom persona."""
        data = self.load_data()
        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        default_id = data["default_persona_id"]

        name = persona_dict.get("name", "").strip() or "Untitled Persona"
        target_id = overwrite_id

        # If overwriting existing custom persona
        existing_idx = None
        if target_id:
            for idx, p in enumerate(custom_personas):
                if p["id"] == target_id:
                    existing_idx = idx
                    break

        if existing_idx is not None:
            # Update existing custom persona
            updated_persona = {
                **persona_dict,
                "id": target_id,
                "name": name,
                "is_system": False
            }
            custom_personas[existing_idx] = updated_persona
            saved_id = target_id
        else:
            # Generate new unique id
            base_id = self._slugify(name)
            candidate_id = base_id
            existing_all_ids = {p["id"] for p in SYSTEM_PERSONAS} | {p["id"] for p in custom_personas}
            counter = 1
            while candidate_id in existing_all_ids:
                candidate_id = f"{base_id}-{counter}"
                counter += 1

            new_persona = {
                **persona_dict,
                "id": candidate_id,
                "name": name,
                "is_system": False
            }
            custom_personas.append(new_persona)
            saved_id = candidate_id

        # Persist custom personas to file
        disk_data = {
            "default_persona_id": default_id,
            "custom_personas": custom_personas
        }
        self.save_data(disk_data)

        res = self.load_data()
        res["saved_persona_id"] = saved_id
        return res

    def set_default(self, persona_id: str) -> Dict[str, Any]:
        """Sets the specified persona id as active default."""
        data = self.load_data()
        all_ids = {p["id"] for p in data["personas"]}
        if persona_id not in all_ids:
            persona_id = DEFAULT_PERSONA_ID

        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        disk_data = {
            "default_persona_id": persona_id,
            "custom_personas": custom_personas
        }
        self.save_data(disk_data)
        return self.load_data()

    def delete_persona(self, persona_id: str) -> Dict[str, Any]:
        """Deletes a custom persona (system personas cannot be deleted)."""
        data = self.load_data()
        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        default_id = data["default_persona_id"]

        # Filter out persona
        updated_custom = [p for p in custom_personas if p["id"] != persona_id]

        # If deleted persona was default, fallback to system default
        if default_id == persona_id:
            default_id = DEFAULT_PERSONA_ID

        disk_data = {
            "default_persona_id": default_id,
            "custom_personas": updated_custom
        }
        self.save_data(disk_data)
        return self.load_data()


persona_manager = PersonaManager()
