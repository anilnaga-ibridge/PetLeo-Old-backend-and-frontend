from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Subscription, Plans
from .serializers import SubscriptionSerializer
from ServiceProvider.models import MainUser, ClientPlanHistory
from datetime import date, timedelta
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed

class SubscriptionView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        """Create a new subscription."""
        # user_id = request.query_params.get('userId')
        plan_id = request.data.get('plan_id')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        # Validate user existence
        try:
            user = MainUser.objects.get(id=user_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'Invalid User'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate plan existence
        try:
            plan = Plans.objects.get(id=plan_id)
        except Plans.DoesNotExist:
            return Response({'error': 'Invalid plan selected'}, status=status.HTTP_400_BAD_REQUEST)

        # Expire existing active subscriptions
        Subscription.objects.filter(user=user, status='active').update(status='expired')

        # Create new subscription
        subscription = Subscription.objects.create(
            user=user,
            plan=plan,
            price=plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice
        )

        return Response(SubscriptionSerializer(subscription).data, status=status.HTTP_201_CREATED)


class UpgradePlanAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # user_id = request.data.get('user_id')
        plan_id = request.data.get('plan_id')
        duration_days = int(request.data.get('duration_days', 30))
        amount = request.data.get('amount')
        payment_mode = request.data.get('payment_mode', 'manual')
        transaction_id = request.data.get('transaction_id')

        if not user_id or not plan_id:
            return Response({'error': 'user_id and plan_id are required'}, status=400)

        try:
            user = MainUser.objects.get(id=user_id)
            plan = Plans.objects.get(id=plan_id)

            # Expire existing subscriptions
            Subscription.objects.filter(user=user, status='active').update(status='expired')
            ClientPlanHistory.objects.filter(user=user, status='active').update(status='expired')

            # Create new subscription
            start = date.today()
            end = start + timedelta(days=duration_days)
            Subscription.objects.create(user=user, plan=plan, start_date=start, end_date=end, status='active')

            # Update user currentPlan
            user.currentPlan = plan
            user.save()

            # Save to history
            ClientPlanHistory.objects.create(
                user=user,
                plan=plan,
                start_date=start,
                end_date=end,
                amount=amount,
                status='active',
                payment_mode=payment_mode,
                transaction_id=transaction_id
            )

            return Response({'message': 'Plan upgraded successfully.'})
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
        except Plans.DoesNotExist:
            return Response({'error': 'Plan not found'}, status=404)
