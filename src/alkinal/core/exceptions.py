class ALKINALException(Exception):
    """Exception de base pour ALKINAL"""
    pass


class VerbNotFoundError(ALKINALException):
    """Verbe non trouvé"""
    pass


class InvalidVerbError(ALKINALException):
    """Verbe invalide"""
    pass


class InvalidTenseError(ALKINALException):
    """Temps invalide"""
    pass


class InvalidPersonError(ALKINALException):
    """Personne invalide"""
    pass