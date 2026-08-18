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
        "id": "carnival-celebration-key",
        "name": "Celebration Key Private Island & Excel Ship (Bahamas)",
        "description": "Carnival Excel-class ship with iconic winged funnel docked at Celebration Key with turquoise lagoons and Suncastle",
        "is_system": True,
        "demographic": "Beachgoers, families, and couples relaxing on the pristine white-sand shores of Carnival's Celebration Key",
        "activity": "Imposing flagship Carnival Excel-class cruise ship with iconic red-white-and-blue winged funnel docked at the pier at Celebration Key, towering Suncastle portal in background, crystal-clear turquoise lagoons, vacationers enjoying private cabanas on powdery white sand under radiant Bahamian sunshine.",
        "hex_colors": ["#E03A3E", "#005A9C", "#00A3E0", "#FFB81C", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "CelebrationKey_Exclusive",
            "Demographic": "Island Beach Cruisers",
            "Product": "Celebration Key Bahamas Escapes"
        }
    },
    {
        "id": "carnival-half-moon-cay",
        "name": "Half Moon Cay Island Anchorage & Beachfront Cabanas",
        "description": "Carnival cruise ship anchored in calm turquoise bay off Half Moon Cay's crescent white-sand beach",
        "is_system": True,
        "demographic": "Vacationers enjoying pristine crescent beach, horseback riding in shallow surf, and island cabanas",
        "activity": "Modern Carnival cruise ship anchored in the shallow translucent azure waters off Half Moon Cay, crescent-shaped powdery white sand beach, private luxury pastel cabanas nestled in coconut palms, vacationers swimming in calm crystal-clear water under bright tropical morning sun with crisp specular catchlights.",
        "hex_colors": ["#005A9C", "#E03A3E", "#00A3E0", "#2EC4B6", "#F4EBD9"],
        "tags": {
            "Seasonality": "Summer 2026",
            "Campaign": "HalfMoonCay_Paradise",
            "Demographic": "Beach Lovers & Nature Explorers",
            "Product": "Private Island Paradise Cruising"
        }
    },
    {
        "id": "carnival-mardi-gras-sea",
        "name": "Carnival Mardi Gras Ship at Sea (Golden Hour)",
        "description": "Dramatic maritime portrait of Carnival Mardi Gras sailing across open ocean at sunset with BOLT rollercoaster",
        "is_system": True,
        "demographic": "Wide dramatic maritime angle of Carnival Mardi Gras sailing full speed on open ocean with guests on upper decks",
        "activity": "Dramatic three-quarter profile of the massive Carnival Mardi Gras cruise ship with navy blue hull and red wave livery gliding through shimmering golden-hour ocean swells, signature winged funnel glowing in sunset light, BOLT coaster track on the sky deck, glowing amber cabin lights reflecting on deep blue water.",
        "hex_colors": ["#005A9C", "#E03A3E", "#F28C38", "#FFE66D", "#0B2545"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "MardiGras_Flagship",
            "Demographic": "All Cruise Audiences",
            "Product": "Mardi Gras Caribbean Voyages"
        }
    },
    {
        "id": "carnival-amber-cove",
        "name": "Amber Cove Resort Port & Overwater Cabanas",
        "description": "Carnival ship docked against lush tropical green mountain backdrop at Amber Cove Dominican Republic",
        "is_system": True,
        "demographic": "Guests relaxing by overwater bungalows and resort lagoon pool overlooking docked Carnival ship",
        "activity": "Stunning wide view of a modern Carnival cruise ship docked at Amber Cove with dramatic lush green Dominican mountain ridges in background, overwater luxury bungalows over turquoise lagoon, happy vacationers by the sparkling pool deck, warm radiant tropical sunlight.",
        "hex_colors": ["#005A9C", "#E03A3E", "#2EC4B6", "#FFB81C", "#F4EBD9"],
        "tags": {
            "Seasonality": "Spring 2026",
            "Campaign": "AmberCove_Adventures",
            "Demographic": "Resort & Island Adventurers",
            "Product": "Dominican Republic & Caribbean Itineraries"
        }
    },
    {
        "id": "carnival-family-fun",
        "name": "Family Fun Cruisers (Age 30–45)",
        "description": "Multicultural family celebrating sunny pool deck and Lido waterworks activities with joyful authentic smiles",
        "is_system": True,
        "demographic": "Multicultural family (parents in 30s-40s with children aged 6-12) enjoying Lido deck vacation activities",
        "activity": "Laughing together by the cruise ship resort pool deck and WaterWorks splash park, warm Caribbean sunshine, genuine joyful expressions, stylish resort-casual swimwear and sun hats, sparkling turquoise water bokeh in background.",
        "hex_colors": ["#E03A3E", "#005A9C", "#00A3E0", "#FFB81C", "#FFFFFF"],
        "tags": {
            "Seasonality": "Summer 2026",
            "Campaign": "ChooseFun_Summer2026",
            "Demographic": "Families with Kids 6-12",
            "Product": "7-Day Caribbean Cruise"
        }
    },
    {
        "id": "carnival-balcony-couples",
        "name": "Ocean Balcony Couples & Romance (Age 26–38)",
        "description": "Chic couple toasting at golden hour on a private ocean stateroom balcony overlooking azure sea waves",
        "is_system": True,
        "demographic": "Diverse couple in late 20s or 30s relaxing on a private ship stateroom balcony overlooking the azure ocean",
        "activity": "Toasting with tropical beverages at golden hour on an oceanview stateroom balcony, gentle sea breeze, warm sunset glow reflecting on ocean waves, intimate candid laughter, chic resort-evening attire.",
        "hex_colors": ["#005A9C", "#E03A3E", "#F28C38", "#FFE66D", "#0B2545"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "OceanMoments_2026",
            "Demographic": "Couples & Honeymooners 26-38",
            "Product": "Balcony Stateroom Escapes"
        }
    },
    {
        "id": "carnival-adventure-seekers",
        "name": "Active Shore Excursion Seekers (Age 22–35)",
        "description": "Energetic group of friends on a tropical catamaran and reef excursion in crystal-clear turquoise waters",
        "is_system": True,
        "demographic": "Group of adventurous friends in 20s and 30s enjoying tropical island shore excursions",
        "activity": "Catamaran sailing and snorkeling near a coral reef in crystal-clear turquoise waters, high-key tropical sunlight, vibrant water splashes, authentic thrilled expressions, colorful excursion gear with subtle Carnival accents.",
        "hex_colors": ["#00A3E0", "#005A9C", "#E03A3E", "#2EC4B6", "#F4EBD9"],
        "tags": {
            "Seasonality": "Spring 2026",
            "Campaign": "IslandAdventures_Q2",
            "Demographic": "Young Adults & Friends 22-35",
            "Product": "Shore Excursions & Water Sports"
        }
    },
    {
        "id": "carnival-silver-cruisers",
        "name": "Silver Waves Mature Cruisers (Age 55–70)",
        "description": "Active mature couple enjoying a sunset teak promenade walk and fine specialty dining",
        "is_system": True,
        "demographic": "Active mature couple in 60s enjoying scenic ocean cruising and promenade deck walking",
        "activity": "Strolling along the sunset teak promenade deck overlooking the calm ocean horizon, soft golden-hour maritime illumination, radiant smiling warmth, elegant smart-casual cruise attire.",
        "hex_colors": ["#005A9C", "#E03A3E", "#000000", "#D4AF37", "#F8F9FA"],
        "tags": {
            "Seasonality": "Autumn 2026",
            "Campaign": "SilverWaves_Discovery",
            "Demographic": "Mature Adults 55-70",
            "Product": "Grand Alaska & Transatlantic Voyages"
        }
    }
]

DEFAULT_PERSONA_ID = "carnival-family-fun"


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
