# from django.utils import timezone
# from rest_framework import status
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from django.utils.http import urlsafe_base64_decode
# from django.utils.encoding import force_str
# from django.contrib.auth.hashers import make_password


# # class CreatePasswordAPIView(APIView):
# #     def post(self, request, format=None):
# #         encoded_id = request.query_params.get('id')
# #         new_password = request.data.get('password')
# #
# #         if not encoded_id:
# #             return Response({'error': "User ID is required"}, status=status.HTTP_400_BAD_REQUEST)
# #
# #         if not new_password:
# #             return Response({'error': 'Password is required'}, status=status.HTTP_400_BAD_REQUEST)
# #
# #         try:
# #             # Decode the ID
# #             decoded_bytes = urlsafe_base64_decode(encoded_id)
# #             decoded_id = force_str(decoded_bytes)
# #
# #             # Retrieve the subuser object
# #             user = Subuser.objects.get(pk=decoded_id)
# #         except (Subuser.DoesNotExist, TypeError, ValueError, OverflowError):
# #             return Response({'error': 'User not found or invalid ID.'}, status=status.HTTP_404_NOT_FOUND)
# #
# #         # Hash and set the new password
# #         user.password = make_password(new_password)
# #         user.is_subuser_created_password = True
# #         user.save()
# #
# #         return Response({'message': 'Password updated successfully'}, status=status.HTTP_200_OK)


# # class CreatePasswordAPIView(APIView):
# #     def post(self, request, format=None):
# #         print('request.data', request.data)
# #         encoded_id = request.query_params.get('id')
# #         token = request.query_params.get('token')
# #         new_password = request.data.get('password')
# #         print('token, new_password', token, new_password)
# #
# #         if not token:
# #             return Response({'error': "Token is required"}, status=status.HTTP_400_BAD_REQUEST)
# #
# #         if not new_password:
# #             return Response({'error': 'Password is required'}, status=status.HTTP_400_BAD_REQUEST)
# #         try:
# #             if not encoded_id:
# #                 return Response({'error': "User ID is required"}, status=status.HTTP_400_BAD_REQUEST)
# #             # Decode the ID
# #             decoded_bytes = urlsafe_base64_decode(encoded_id)
# #             decoded_id = force_str(decoded_bytes)
# #
# #                 # Retrieve the subuser object
# #             user = Subuser.objects.get(pk=decoded_id)
# #         except (Subuser.DoesNotExist, TypeError, ValueError, OverflowError):
# #                 return Response({'error': 'User not found or invalid ID.'}, status=status.HTTP_404_NOT_FOUND)
# #
# #             # Hash and set the new password
# #         user.password = make_password(new_password)
# #         user.is_subuser_created_password = True
# #         user.save()
# #
# #         try:
# #             customer = CustomerModel.objects.get(reset_password_token=token, reset_password_expiry__gte=timezone.now())
# #             print('customer', customer)
# #         except CustomerModel.DoesNotExist:
# #             return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_404_NOT_FOUND)
# #
# #         # Hash and set the new password
# #         customer.password = make_password(new_password)
# #         customer.is_verified = True
# #         customer.reset_password_token = None
# #         customer.reset_password_expiry = None
# #         customer.save()
# #
# #         try:
# #             boarder = BoarderList.objects.get(reset_password_token=token, reset_password_expiry__gte=timezone.now())
# #
# #         return Response({'message': 'Password updated successfully'}, status=status.HTTP_200_OK)
# class CreatePasswordThroughLink(APIView):
#     def post(self, request):
#         encoded_id = request.query_params.get('id')
#         token = request.query_params.get('token')
#         new_password = request.data.get('password')

#         if not new_password:
#             return Response({'error': 'Password is required'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             subuser = Subuser.objects.get(id=encoded_id)
#         except Subuser.DoesNotExist:
#             subuser = None

#         # try:
#         #     customer = CustomerModel.objects.get(reset_password_token=token)
#         # except CustomerModel.DoesNotExist:
#         #     customer = None

#         # try:
#         #     boarder = BoarderList.objects.get(reset_password_token=token)
#         # except BoarderList.DoesNotExist:
#         #     boarder = None

#         # Handle Subuser
#         if subuser and subuser.role == 'subuser':
#             if not encoded_id:
#                 return Response({'error': "User ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             try:
#                 decoded_bytes = urlsafe_base64_decode(encoded_id)
#                 decoded_id = force_str(decoded_bytes)

#                 user = Subuser.objects.get(pk=decoded_id)
#             except (Subuser.DoesNotExist, TypeError, ValueError, OverflowError):
#                 return Response({'error': 'User not found or invalid ID.'}, status=status.HTTP_404_NOT_FOUND)

#             user.password = make_password(new_password)
#             user.is_subuser_created_password = True
#             user.save()
#             return Response({'message': 'Password saved successfully'}, status=status.HTTP_200_OK)

#         # Handle Customer
#         # elif customer and customer.role == 'customer':
#         #     try:
#         #         customer = CustomerModel.objects.get(reset_password_token=token, reset_password_expiry__gte=timezone.now())
#         #     except CustomerModel.DoesNotExist:
#         #         return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_404_NOT_FOUND)
#         #
#         #     customer.password = make_password(new_password)
#         #     customer.is_verified = True
#         #     customer.reset_password_token = None
#         #     customer.reset_password_expiry = None
#         #     customer.save()
#         #     return Response({'message': 'Password saved successfully'}, status=status.HTTP_200_OK)
#         #
#         # # Handle Boarder
#         # elif boarder and boarder.role == 'boarder':
#         #     try:
#         #         boarder = BoarderList.objects.get(reset_password_token=token, reset_password_expiry__gte=timezone.now())
#         #     except BoarderList.DoesNotExist:
#         #         return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_404_NOT_FOUND)
#         #
#         #     boarder.password = make_password(new_password)
#         #     boarder.is_password_created = True
#         #     boarder.reset_password_token = None
#         #     boarder.reset_password_expiry = None
#         #     boarder.save()  # Fixed: boarder.save(), not customer.save()
#         #     return Response({'message': 'Password saved successfully'}, status=status.HTTP_200_OK)

#         return Response({'error': 'Error saving the password.'}, status=status.HTTP_400_BAD_REQUEST)