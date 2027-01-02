"""Static bot messages. Safety-critical texts are constants, never LLM-generated.

Drafts from PLAN.md: confirm wording, numbers and deadlines with the insurer.
"""

# VERIFY: 15 protection civile, 141 SAMU, 19 police, 177 gendarmerie.
EMERGENCY_NUMBERS = {
    "Protection civile": "15",
    "SAMU": "141",
    "Police": "19",
    "Gendarmerie": "177",
}

NO_PLATE_FOUND = (
    "Nous n'avons pas pu vérifier votre véhicule. "
    "Un conseiller va vous contacter rapidement."
)

UNPAID = (
    "Votre contrat n'est pas actif pour le moment. "
    "Merci de régulariser votre paiement pour l'activer, puis de nous rappeler."
)

# VERIFY: legal declaration deadline with the insurer.
CONSTAT_AMIABLE = (
    "Voici les étapes du constat amiable :\n"
    "1. Remplissez le constat avec l'autre conducteur.\n"
    "2. Prenez des photos des véhicules et des lieux.\n"
    "3. N'admettez aucune responsabilité.\n"
    "4. Déclarez le sinistre à votre assureur dans le délai légal."
)

END_CONSTATEUR = "C'est noté. Un constateur va vous contacter très bientôt."
