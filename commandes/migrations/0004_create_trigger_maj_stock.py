from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('commandes', '0003_alter_notation_options_alter_notation_auteur_and_more'),
    ]

    operations = [
        migrations.RunSQL(
            """
            CREATE TRIGGER maj_stock_apres_commande
            AFTER INSERT ON commandes_detailscommande
            BEGIN
                UPDATE produits_stock
                SET quantite = quantite - NEW.quantite
                WHERE produit_id = (SELECT produit_id FROM produits_offreproduit WHERE id = NEW.offre_produit_id)
                  AND producteur_id = (SELECT producteur_id FROM produits_offreproduit WHERE id = NEW.offre_produit_id);
            END;
            """,
            reverse_sql="DROP TRIGGER IF EXISTS maj_stock_apres_commande;"
        ),
    ]
