from flask import current_app
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from flask_login import current_user
from wtforms import (
    StringField, PasswordField, SubmitField, BooleanField, TextAreaField,
    IntegerField, SelectField, HiddenField
)
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Regexp, Optional

# Note: do NOT import wtforms.ext.sqlalchemy (removed in WTForms 3.x)
# Provide a helper to get category choices at runtime (inside app/request context)
from flaskDemo.models import Category, User, UserInfo

def get_category_choices():
    """
    Returns list of tuples [(id, name), ...].
    MUST be called inside an application or request context.
    """
    # This will raise RuntimeError if called outside app context -> caller should handle
    cats = Category.query.all()
    return [(c.categoryID, c.categoryName) for c in cats]

# Fix regex raw-string warning (use r'...' to avoid invalid escape sequences)
regex1 = r'^((((19|20)(([02468][048])|([13579][26]))-02-29))|((20[0-9][0-9])|(19[0-9][0-9]))-((((0[1-9])'
regex2 = r'|(1[0-2]))-((0[1-9])|(1\d)|(2[0-8])))|((((0[13578])|(1[02]))-31)|(((0[1,3-9])|(1[0-2]))-(29|30)))))$'
regex = regex1 + regex2

# ---------- Forms ----------

class RegistrationForm(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=2, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password',
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is taken. Please choose a different one.')
    
    def validate_password(self, password):
        if len(password.data) < 5:
            raise ValidationError('Password must be at least 5 characters.')

class AddNewUserForm(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=2, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password',
                                     validators=[DataRequired(), EqualTo('password')])
    
    isAdmin = BooleanField()
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is taken. Please choose a different one.')
    
    def validate_password(self, password):
        if len(password.data) < 5:
            raise ValidationError('Password must be at least 5 characters.')

class LoginForm(FlaskForm):
    username = StringField('Username',
                        validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class UpdateAccountForm(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    picture = FileField('Update Profile Picture', validators=[FileAllowed(['jpg', 'png'])])
    submit = SubmitField('Update')

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('That username is taken. Please choose a different one.')

    def validate_email(self, email):
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('That email is taken. Please choose a different one.')

class CheckoutForm(FlaskForm):
    quantity = StringField()
    submit = SubmitField('Update')

class ProductForm(FlaskForm):
    price = StringField('Price', validators=[DataRequired()])
    description = TextAreaField('description', validators=[DataRequired()])
    quantity = StringField('quantity', validators = [DataRequired()])
    picture = FileField('Product Picture', validators=[FileAllowed(['jpg', 'png'])])
    productName = StringField('Product Name', validators=[DataRequired()])
    categoryName = SelectField("Product categoryName", choices=[], coerce=int)
    submit = SubmitField('ADD')

    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        # populate choices only when app/request context is active
        try:
            self.categoryName.choices = get_category_choices()
        except RuntimeError:
            # no app context: leave choices empty, routes should populate if needed
            self.categoryName.choices = []

class ProductUpdateForm(FlaskForm):
    price = StringField('Price', validators=[DataRequired()])
    description = TextAreaField('description', validators=[DataRequired()])
    quantity = StringField('quantity', validators = [DataRequired()])
    picture = FileField('Product Picture', validators=[FileAllowed(['jpg', 'png'])])
    productName = StringField('Product Name', validators=[DataRequired()])
    categoryName = SelectField("Product categoryName", choices=[], coerce=int)
    submit = SubmitField('Update')

    def __init__(self, *args, **kwargs):
        super(ProductUpdateForm, self).__init__(*args, **kwargs)
        try:
            self.categoryName.choices = get_category_choices()
        except RuntimeError:
            self.categoryName.choices = []

class CategoryForm(FlaskForm):
    categoryName = StringField("Product categoryName", validators=[DataRequired()])
    submit = SubmitField('Update')

class CategoryUpdateForm(FlaskForm):
    categoryName = SelectField("Product categoryName", choices=[], coerce=int)
    submit = SubmitField('Update')

    def __init__(self, *args, **kwargs):
        super(CategoryUpdateForm, self).__init__(*args, **kwargs)
        try:
            self.categoryName.choices = get_category_choices()
        except RuntimeError:
            self.categoryName.choices = []

class UserInfoForm(FlaskForm):
    nickname = StringField('Give a Name to this User Info!',validators=[DataRequired()])
    fullname = StringField('Full Name',validators=[DataRequired(), Length(min=2, max=20)])
    address = TextAreaField('Address', validators=[DataRequired() ])
    zipcode = IntegerField('Zip Code',validators=[DataRequired()])
    city = StringField('City',validators=[DataRequired(), Length(min=2, max=20)])
    state = StringField('State',validators=[DataRequired(), Length(min=2, max=10)])
    phone = IntegerField('Phone Number',validators=[DataRequired()])
    submit = SubmitField('Add Info')

    def validate_userinfo(self, nickname):
        user = UserInfo.query.filter_by(nickname=nickname.data).first()
        if user:
            raise ValidationError('This Nickname is taken. Please choose a different one.')

class UpdateUserInfoForm(FlaskForm):
    nickname = StringField('Give a Name to this User Info!',validators=[DataRequired()])
    fullname = StringField('Full Name',validators=[DataRequired()])
    address = TextAreaField('Address', validators=[DataRequired()])
    zipcode = IntegerField('Zip Code',validators=[DataRequired()])
    city = StringField('City',validators=[DataRequired(), Length(min=2, max=20)])
    state = StringField('State',validators=[DataRequired(), Length(min=2, max=10)])
    phone = IntegerField('Phone Number',validators=[DataRequired()])
    submit = SubmitField('Edit Info')
    
    def validate_userinfo(self, userinfoid):
        user = UserInfo.query.filter_by(userinfoid=userinfoid.data).first()
        if user:
            raise ValidationError('This Nickname is taken. Please choose a different one.')

class SearchForm(FlaskForm):
    choices = [('Category', 'Category'),
               ('Price', 'Price'),
               ('ProductName', 'ProductName')]
    select = SelectField('Search for:', choices=choices)
    search = StringField('')