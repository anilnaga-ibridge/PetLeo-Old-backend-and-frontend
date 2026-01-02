from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from rest_framework.response import Response

def custom_paginate_queryset(queryset, request_data, serializer_class):
    """
    Custom pagination utility.
    
    Parameters:
    - queryset: The queryset to paginate.
    - request_data: The request data containing pagination parameters.
    - serializer_class: The serializer class to serialize the queryset.
    
    Returns:
    - A paginated response dictionary.
    """
    page_size = int(request_data.get('page_size', 10))  # Default to 10
    page = int(request_data.get('page', 1))

    # If page_size == -1, return all data without pagination
    if page_size == -1:
        serializer = serializer_class(queryset, many=True)
        return {
            'results': serializer.data,
            'total_count': queryset.count(),
            'page': 1,
            'pages': 1
        }

    # Paginate queryset
    paginator = Paginator(queryset, page_size)
    total_count = paginator.count
    try:
        paginated_queryset = paginator.page(page)
    except PageNotAnInteger:
        paginated_queryset = paginator.page(1)
        page = 1
    except EmptyPage:
        paginated_queryset = paginator.page(paginator.num_pages)
        page = paginator.num_pages

    serializer = serializer_class(paginated_queryset, many=True)

    return {
        'results': serializer.data,
        'total_count': total_count,
        'page': page,
        'pages': paginator.num_pages
    }
