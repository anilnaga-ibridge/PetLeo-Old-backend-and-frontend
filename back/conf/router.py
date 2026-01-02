# tenants.routers.py

from django_tenants.routers import TenantSyncRouter

#
# class TenantRouter(TenantSyncRouter):
#     def db_for_read(self, model, **hints):
#         """
#         Route all reads to the specific tenant schema.
#         """
#         if hasattr(model, '_meta') and hasattr(model._meta, 'app_label'):
#             # Example: route ConsumerApp and ServiceProviderApp to their respective schemas
#             if model._meta.app_label in ['ConsumerApp', 'ServiceProviderApp']:
#                 return model._meta.app_label
#         return TenantSyncRouter.db_for_read(self, model, **hints)
#
#     def db_for_write(self, model, **hints):
#         """
#         Route all writes to the specific tenant schema.
#         """
#         if hasattr(model, '_meta') and hasattr(model._meta, 'app_label'):
#             # Example: route ConsumerApp and ServiceProviderApp to their respective schemas
#             if model._meta.app_label in ['ConsumerApp', 'ServiceProviderApp']:
#                 return model._meta.app_label
#         return TenantSyncRouter.db_for_write(self, model, **hints)
#
#
# class MongoDBRouter:
#     """
#     A router to control all database operations on models in the 'logs' app.
#     """
#     def db_for_read(self, model, **hints):
#         """
#         Direct read operations for the 'UserActionLog' model to MongoDB.
#         """
#         if model._meta.app_label == 'logs':
#             return 'mongo'
#         return None
#
#     def db_for_write(self, model, **hints):
#         """
#         Direct write operations for the 'UserActionLog' model to MongoDB.
#         """
#         if model._meta.app_label == 'logs':
#             return 'mongo'
#         return None
#
#     def allow_relation(self, obj1, obj2, **hints):
#         """
#         Allow relations only if both models are in the 'logs' app or they are related to the 'logs' app.
#         """
#         if obj1._meta.app_label == 'logs' or obj2._meta.app_label == 'logs':
#             return True
#         return None
#
#
#
# # class TenantRouter(TenantSyncRouter):
# #     def db_for_read(self, model, **hints):
# #         """
# #         Route all reads to the specific tenant schema.
# #         """
# #         if hasattr(model, '_meta') and hasattr(model._meta, 'app_label'):
# #             # Example: route ConsumerApp and ServiceProviderApp to their respective schemas
# #             if model._meta.app_label in ['ConsumerApp', 'ServiceProviderApp']:
# #                 return model._meta.app_label
# #         return super().db_for_read(model, **hints)
# #
# #     def db_for_write(self, model, **hints):
# #         """
# #         Route all writes to the specific tenant schema.
# #         """
# #         if hasattr(model, '_meta') and hasattr(model._meta, 'app_label'):
# #             # Example: route ConsumerApp and ServiceProviderApp to their respective schemas
# #             if model._meta.app_label in ['ConsumerApp', 'ServiceProviderApp']:
# #                 return model._meta.app_label
# #         return super().db_for_write(model, **hints)
#
#
# # class MongoDBRouter:
# #     def db_for_read(self, model, **hints):
# #         if model._meta.app_label == 'TestMongoDb':
# #             return 'mongodb'
# #         return 'default'
# #
# #     def db_for_write(self, model, **hints):
# #         if model._meta.app_label == 'TestMongoDb':
# #             return 'mongodb'
# #         return 'default'
# #
# #     def allow_migrate(self, db, app_label, model_name=None, **hints):
# #         if app_label == 'TestMongoDb':
# #             return db == 'mongodb'
# #         return db == 'default'


class LogsDatabaseRouter:
    def db_for_read(self, model, **hints):
        if model.__name__ == 'UserActionLog':
            return 'mongodb'
        return 'default'

    def db_for_write(self, model, **hints):
        if model.__name__ == 'UserActionLog':
            return 'mongodb'
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return True
