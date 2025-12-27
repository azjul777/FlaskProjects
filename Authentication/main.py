from flask import Flask, render_template, request
from forms import LoginForm
from flask_bootstrap import Bootstrap5

app = Flask(__name__)
bootstrap = Bootstrap5(app)

app.secret_key = "some secret string"

@app.route("/")
def home():
    return render_template('index.html')

@app.route("/login", methods=['GET', 'POST'])
def login():
    login_form = LoginForm()
    email = ""
    password = ""

    if request.method == "POST" and login_form.validate_on_submit():
        email = request.form.get('email')
        password = request.form.get('password')
        login_form.email.data = email
        login_form.password.data = password

        if login_form.email.data == "admin@email.com" and login_form.password.data == "12345678":
            return render_template('success.html', form=login_form)
        else:
            return render_template('denied.html', form=login_form)

    return render_template('login.html', form=login_form)


if __name__ == '__main__':
    app.run(debug=True)
