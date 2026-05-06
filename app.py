from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///libreria.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# TABLA INTERMEDIA (N-M)
libro_genero = db.Table(
    'libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libros.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('generos.id'), primary_key=True)
)

# MODELOS
class Autor(db.Model):
    __tablename__ = "autores"
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nacionalidad = db.Column(db.String(100), nullable=False)

    # Relación 1-N (un autor → muchos libros)
    libros = db.relationship('Libro', back_populates='autor', cascade="all, delete")

    def __repr__(self):
        return f"<Autor(nombre={self.nombre}, nacionalidad={self.nacionalidad})>"

class Libro(db.Model):
    __tablename__ = "libros"
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    anio = db.Column(db.Integer, nullable=False)

    # FK (muchos libros → un autor)
    autor_id = db.Column(db.Integer, db.ForeignKey('autores.id'))
    autor = db.relationship('Autor', back_populates='libros')

    # Relación N-M con Genero
    generos = db.relationship('Genero', secondary=libro_genero, back_populates='libros')

    def __repr__(self):
        return f"<Libro(titulo={self.titulo}, anio={self.anio})>"

class Genero(db.Model):
    __tablename__ = "generos"
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

    # Relación N-M
    libros = db.relationship('Libro', secondary=libro_genero, back_populates='generos')

    def __repr__(self):
        return f"<Genero(nombre={self.nombre})>"

# FUNCIONES
# 1. Crear base de datos
def init_db():
    with app.app_context():
        db.create_all()
        print("Base de datos creada correctamente")

# 2. Insertar datos
def insertar_datos():
    with app.app_context():
        # Autores
        a1 = Autor(nombre="Gabriel García Márquez", nacionalidad="Colombiano")
        a2 = Autor(nombre="Isaac Asimov", nacionalidad="Ruso-Americano")
        a3 = Autor(nombre="J.K. Rowling", nacionalidad="Británica")

        # Géneros
        g1 = Genero(nombre="Ficción")
        g2 = Genero(nombre="Ciencia")
        g3 = Genero(nombre="Historia")
        g4 = Genero(nombre="Tecnología")

        # Libros
        l1 = Libro(titulo="Cien años de soledad", anio=1967, autor=a1)
        l2 = Libro(titulo="El amor en los tiempos del cólera", anio=1985, autor=a1)
        l3 = Libro(titulo="Fundación", anio=1951, autor=a2)
        l4 = Libro(titulo="Yo, Robot", anio=1950, autor=a2)
        l5 = Libro(titulo="Harry Potter", anio=1997, autor=a3)

        # Asociaciones N-M
        l1.generos = [g1, g3]
        l2.generos = [g1]
        l3.generos = [g2]
        l4.generos = [g2, g4]
        l5.generos = [g1]

        db.session.add_all([a1, a2, a3, g1, g2, g3, g4, l1, l2, l3, l4, l5])
        db.session.commit()

        print("Datos insertados correctamente")

# 3. Consultar datos
def consultar_datos():
    with app.app_context():
        print("\nAutores y sus libros:")
        autores = Autor.query.all()
        for autor in autores:
            print(autor)
            for libro in autor.libros:
                print("  -", libro)

        print("\nGéneros y sus libros:")
        generos = Genero.query.all()
        for genero in generos:
            print(genero)
            for libro in genero.libros:
                print("  -", libro)

# 4. Actualizar datos
def actualizar_datos():
    with app.app_context():
        print("\nActualizando libro...")
        libro = Libro.query.filter_by(id=1).first()
        if libro:
            libro.titulo = "Cien años de soledad (Edición especial)"
            db.session.commit()
            print("Libro actualizado:", libro)
        else:
            print("Libro no encontrado")

# 5. Eliminar datos (cascade)
def eliminar_datos():
    with app.app_context():
        print("\nEliminando autor...")
        autor = Autor.query.filter_by(id=1).first()

        if autor:
            db.session.delete(autor)
            db.session.commit()
            print("Autor eliminado (sus libros también)")
        else:
            print("Autor no encontrado")

if __name__ == "__main__":
    init_db()
    insertar_datos()
    consultar_datos()
    actualizar_datos()
    eliminar_datos()
