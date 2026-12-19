
# ShopEase – Simple E-commerce Store

## Project Overview
ShopEase is a simple e-commerce web application developed as part of the CodeAlpha Internship Program.

The application allows customers to browse products, view product details, register accounts, log in, add products to a shopping cart, and place orders online.

## Technologies Used
- HTML5
- CSS3
- JavaScript
- Python
- Django
- SQLite

## Main Features
- Customer registration and login
- Product listings and categories
- Individual product detail pages
- Shopping cart with quantity controls
- Automatic cart total calculation
- Checkout and order processing
- Order confirmation page
- Automatic product stock management
- Django administration dashboard

## Project Structure
- config/ – Django project configuration
- store/ – Main e-commerce application
- templates/ – HTML pages
- static/ – CSS, JavaScript and images
- manage.py – Django management utility

## Installation and Setup

1. Clone or download this repository.

2. Open the project folder in your terminal.

3. Create a virtual environment:

   python -m venv venv

4. Activate the virtual environment on Windows:

   venv\Scripts\activate

5. Install the required packages:

   pip install -r requirements.txt

6. Apply database migrations:

   python manage.py migrate

7. Create an administrator account:

   python manage.py createsuperuser

8. Start the development server:

   python manage.py runserver

9. Open your browser and visit:

   http://127.0.0.1:8000/

## Administration
Access the Django administration dashboard at:

http://127.0.0.1:8000/admin/

## Developer
Developed by: ShopEase Project Developer

## Internship
CodeAlpha Internship Program
