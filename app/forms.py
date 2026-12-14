from datetime import date
from flask_wtf import FlaskForm
from wtforms import DateField, IntegerField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional, ValidationError
from .models import Uzytkownik


class FormularzLogowania(FlaskForm):
    login = StringField("Login", validators=[DataRequired(message="Podaj login.")])
    haslo = PasswordField("Hasło", validators=[DataRequired(message="Podaj hasło.")])
    zaloguj = SubmitField("Zaloguj się")


class FormularzRejestracji(FlaskForm):
    login = StringField("Login", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email(message="Niepoprawny adres email.")])
    nick_chesscom = StringField("Nick na Chess.com (opcjonalnie)", validators=[Optional(), Length(max=64)])
    haslo = PasswordField("Hasło", validators=[DataRequired(), Length(min=6, message="Minimum 6 znaków.")])
    powtorz_haslo = PasswordField("Powtórz hasło", validators=[DataRequired(), EqualTo("haslo", message="Hasła muszą być identyczne.")])
    zarejestruj = SubmitField("Utwórz konto")

    def validate_login(self, pole):
        if Uzytkownik.query.filter_by(login=pole.data).first():
            raise ValidationError("Ten login jest już zajęty.")

    def validate_email(self, pole):
        if Uzytkownik.query.filter_by(email=pole.data).first():
            raise ValidationError("Ten adres email jest już zarejestrowany.")


class FormularzPartii(FlaskForm):
    data_partii = DateField("Data partii", default=date.today, validators=[DataRequired()])
    otwarcie_id = SelectField("Otwarcie szachowe", coerce=int, validators=[DataRequired()])
    kolor = SelectField(
        "Kolor bierek",
        choices=[("biale", "Białe"), ("czarne", "Czarne")],
        validators=[DataRequired()],
    )
    wynik = SelectField(
        "Wynik",
        choices=[("wygrana", "Wygrana (1-0 / 0-1)"), ("remis", "Remis (1/2)"), ("porazka", "Porażka")],
        validators=[DataRequired()],
    )
    liczba_ruchow = IntegerField(
        "Liczba ruchów",
        validators=[DataRequired(), NumberRange(min=1, max=300, message="Podaj wartość z zakresu 1–300.")],
    )
    przebieg_pgn = TextAreaField("Przebieg partii (PGN — klikaj na szachownicy lub wklej)", validators=[Optional(), Length(max=8000)])
    notatka = TextAreaField("Notatka / wnioski z partii", validators=[Optional(), Length(max=500)])
    zapisz = SubmitField("Zapisz partię")


class FormularzOtwarcia(FlaskForm):
    kod_eco = StringField("Kod ECO (np. B20)", validators=[DataRequired(), Length(min=3, max=10)])
    nazwa = StringField("Nazwa otwarcia", validators=[DataRequired(), Length(min=3, max=120)])
    opis = TextAreaField("Krótki opis", validators=[Optional(), Length(max=500)])
    zapisz = SubmitField("Dodaj otwarcie")