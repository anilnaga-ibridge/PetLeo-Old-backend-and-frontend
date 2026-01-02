from django.urls import path
from Subscription.views import SubscriptionView, UpgradePlanAPIView

urlpatterns = [
    path('subscription/', SubscriptionView.as_view(), name="subscribe-plan"),
    path('upgrade/', UpgradePlanAPIView.as_view(), name='upgrade-plan-subscription')
]