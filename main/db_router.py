class ManualTruckRouter:
    """
    A router to control all database operations on models in the
    ManualTruck application.
    """
    def db_for_read(self, model, **hints):
        """
        Attempts to read manual_truck models go to manual_trucks_db.
        """
        if model._meta.app_label == 'main' and model._meta.model_name == 'manualtruck':
            return 'manual_trucks_db'
        return None

    def db_for_write(self, model, **hints):
        """
        Attempts to write manual_truck models go to manual_trucks_db.
        """
        if model._meta.app_label == 'main' and model._meta.model_name == 'manualtruck':
            return 'manual_trucks_db'
        return None

    def allow_relation(self, obj1, obj2, **hints):
        """
        Relations between objects are allowed if both objects are
        in the main app.
        """
        # We are explicitly NOT allowing relations between manual_trucks_db and default db
        if obj1._meta.app_label == 'main' and obj1._meta.model_name == 'manualtruck' or \
           obj2._meta.app_label == 'main' and obj2._meta.model_name == 'manualtruck':
           return False
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Make sure the 'manualtruck' model only appears in the
        'manual_trucks_db' database.
        """
        if app_label == 'main':
            if model_name == 'manualtruck':
                return db == 'manual_trucks_db'
            else:
                # Ensure other models of 'main' app don't go to 'manual_trucks_db'
                return db == 'default'
        # Let other apps migrate on the default database
        elif db == 'default':
            return True
            
        return None
