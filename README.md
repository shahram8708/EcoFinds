# EcoFinds – Sustainable Second-Hand Marketplace

[![Python](https://img.shields.io/badge/python-3.11-blue?logo=python)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![GitHub Repo Size](https://img.shields.io/github/repo-size/shahram8708/EcoFinds)](https://github.com/shahram8708/EcoFinds)

---

## 🌱 Project Description

**EcoFinds** is a full-stack web application designed as a **sustainable second-hand marketplace**. Users can **buy and sell pre-owned items** in an eco-friendly way, promoting **sustainable shopping habits** while enjoying a **seamless, user-friendly experience**.

The platform is perfect for anyone who wants to **give new life to pre-owned items**, reduce waste, and participate in a community of environmentally-conscious shoppers.

---

## 🚀 Features

- **User Authentication**
  - Sign up, login, and logout using **Flask-Login**.
  - Passwords securely hashed with **bcrypt**.
  
- **User Profile Management**
  - Edit personal information.
  - Upload an optional profile picture.
  
- **Product Management (CRUD)**
  - Add, edit, delete, and view products.
  
- **Product Listings**
  - Browse products with search and **category-based filtering**.
  
- **Shopping Cart**
  - Add/remove items, view total.
  
- **Purchase History**
  - Track previous purchases.
  
- **Responsive Design**
  - Built with **Bootstrap 5** and custom modern CSS.
  - Mobile-friendly, responsive layout.
  
- **Interactive UI**
  - Smooth hover animations, interactive buttons.
  - Icons using **Bootstrap Icons** or **FontAwesome**.
  
- **Robust Validation & Error Handling**
  - Server-side form validation.
  - Handles errors gracefully to improve user experience.

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask, Flask-Login  
- **Database:** SQLite (PostgreSQL optional)  
- **Frontend:** HTML, Jinja2 templates, Bootstrap 5, custom CSS  
- **Security:** bcrypt password hashing, session management  

---

## 📦 Installation and Setup

Follow these steps to run EcoFinds locally:

1. **Clone the repository**
    ```bash
    git clone https://github.com/shahram8708/EcoFinds.git
    cd EcoFinds
    ```

2. **Create a virtual environment**
    ```bash
    python -m venv venv
    ```

3. **Activate the virtual environment**
    - On Windows:
      ```bash
      venv\Scripts\activate
      ```
    - On macOS/Linux:
      ```bash
      source venv/bin/activate
      ```

4. **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

5. **Initialize the database**
    ```bash
    python
    >>> from app import db
    >>> db.create_all()
    >>> exit()
    ```

6. **Run the Flask app**
    ```bash
    flask run
    ```
    Access the app at [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 🎯 Usage

1. **Sign up** or **login** to create an account.
2. **Browse products** or search/filter by category.
3. **Add products** to your cart.
4. **Manage your profile**, including updating information and uploading a profile picture.
5. **Track previous purchases**.
6. **Add, edit, or remove products** you are selling.

> **Tip:** For better user experience, explore the responsive design on both desktop and mobile devices.

---

## 📁 Folder Structure

````

EcoFinds/
│
├── app.py              # Main Flask application
├── models.py           # Database models
├── forms.py            # Flask-WTF forms
├── requirements.txt    # Project dependencies
├── static/             # CSS, JS, images, icons
├── templates/          # Jinja2 HTML templates
│   ├── base.html       # Main layout
│   ├── index.html      # Homepage
│   └── ...             # Other views
└── README.md           # Project documentation

```

---

## 🤝 Contributing

Contributions are welcome! You can:

- Report bugs via **GitHub Issues**
- Suggest new features
- Submit pull requests with improvements

**Please follow these guidelines:**

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature-name`).
3. Commit your changes (`git commit -m "Add feature"`).
4. Push to your branch (`git push origin feature-name`).
5. Open a pull request.

---

## 📄 License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## 📬 Contact / Author

**Shahram**  
GitHub: [https://github.com/shahram8708](https://github.com/shahram8708)  
Email: *[optional]*  

---

## 🎨 Screenshots / GIFs (Optional)

_Add screenshots of your homepage, product page, cart, or profile page here to showcase the UI._

---

Made with ❤️ for sustainable shopping enthusiasts.