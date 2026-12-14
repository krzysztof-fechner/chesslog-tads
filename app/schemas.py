from marshmallow import Schema, ValidationError, fields, validate, validates
from .extensions import db
from .models import Otwarcie


class OtwarcieSchema(Schema):
    id = fields.Int(dump_only=True)
    kod_eco = fields.Str(required=True, validate=validate.Length(min=3, max=10))
    nazwa = fields.Str(required=True, validate=validate.Length(min=3, max=120))
    opis = fields.Str(allow_none=True, validate=validate.Length(max=500))


class PartiaSchema(Schema):
    id = fields.Int(dump_only=True)
    data_partii = fields.Date(required=True)
    kolor = fields.Str(required=True, validate=validate.OneOf(["biale", "czarne"]))
    wynik = fields.Str(required=True, validate=validate.OneOf(["wygrana", "remis", "porazka"]))
    liczba_ruchow = fields.Int(required=True, validate=validate.Range(min=1, max=300))
    notatka = fields.Str(allow_none=True, validate=validate.Length(max=500))
    user_id = fields.Int(dump_only=True)
    otwarcie_id = fields.Int(required=True)
    otwarcie = fields.Nested(OtwarcieSchema, dump_only=True)

    @validates("otwarcie_id")
    def sprawdz_otwarcie(self, wartosc, **kwargs):
        if db.session.get(Otwarcie, wartosc) is None:
            raise ValidationError("Wybrane otwarcie szachowe nie istnieje.")