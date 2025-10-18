from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q

from . import models
from .models import Property, Photo
from .serializers import PropertyListSerializer, PropertyDetailSerializer, PhotoSerializer
from .permissions import IsOwnerOrReadOnly

class PropertyViewSet(viewsets.ModelViewSet):
    queryset = Property.objects.filter(status__in=["PUBLISHED", "APPROVED", "PENDING"]).select_related("address", "landlord").prefetch_related("photos")
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = []  # we will use custom filtering in get_queryset
    search_fields = ['title', 'description', 'address__city', 'address__district']
    ordering_fields = ['created_at', 'monthly_rent', 'surface']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action in ['list']:
            return PropertyListSerializer
        return PropertyDetailSerializer

    def get_permissions(self):
        if self.action and self.action.startswith('admin_'):
            return [IsAdminUser()]
        if self.action in ['create']:
            return [IsAuthenticated()]
        if self.action in ['partial_update', 'destroy', 'upload_photos', 'delete_photo', 'my_properties']:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return []

    def get_queryset(self):
        qs = Property.objects.all()
        # apply filters from querystring (city, type, min_price, max_price, furnished, number_of_bedrooms, number_of_bathrooms, search)
        city = self.request.query_params.get('city')
        ptype = self.request.query_params.get('type')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        furnished = self.request.query_params.get('furnished')
        nb = self.request.query_params.get('number_of_bedrooms')
        nbath = self.request.query_params.get('number_of_bathrooms')
        search = self.request.query_params.get('search')

        if city:
            qs = qs.filter(address__city__icontains=city)
        if ptype:
            qs = qs.filter(type=ptype)
        if min_price:
            qs = qs.filter(monthly_rent__gte=min_price)
        if max_price:
            qs = qs.filter(monthly_rent__lte=max_price)
        if furnished is not None:
            if furnished.lower() in ['true','1','yes']:
                qs = qs.filter(furnished=True)
            elif furnished.lower() in ['false','0','no']:
                qs = qs.filter(furnished=False)
        if nb:
            qs = qs.filter(number_of_bedrooms=nb)
        if nbath:
            qs = qs.filter(number_of_bathrooms=nbath)
        if search:
            qs = qs.filter(models.Q(title__icontains=search) | models.Q(description__icontains=search) | models.Q(address__city__icontains=search))
        # only published or admin-visible: follow spec — but for listing public, filter by PUBLISHED
        qs = qs.filter(status="PUBLISHED")
        return qs

    @action(detail=False, methods=['get'], url_path='my_properties')
    def my_properties(self, request):
        qs = Property.objects.filter(landlord=request.user)
        serializer = PropertyListSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'], url_path='similar')
    def similar(self, request, pk=None):
        prop = self.get_object()
        qs = Property.objects.filter(type=prop.type, address__city=prop.address.city).exclude(pk=prop.pk)[:10]
        serializer = PropertyListSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='upload_photos')
    def upload_photos(self, request, pk=None):
        prop = self.get_object()
        if prop.landlord_id != request.user.id and not request.user.is_staff:
            return Response({"detail":"Not owner"}, status=status.HTTP_403_FORBIDDEN)
        files = request.FILES.getlist('photos')
        created = []
        for idx, f in enumerate(files):
            p = Photo.objects.create(property=prop, file=f, order=idx)
            created.append(PhotoSerializer(p, context={'request': request}).data)
        return Response(created, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'], url_path='photos/(?P<photo_id>[^/.]+)')
    def delete_photo(self, request, pk=None, photo_id=None):
        prop = self.get_object()
        if prop.landlord_id != request.user.id and not request.user.is_staff:
            return Response({"detail":"Not owner"}, status=status.HTTP_403_FORBIDDEN)
        try:
            photo = prop.photos.get(pk=photo_id)
            photo.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Photo.DoesNotExist:
            return Response({"detail":"Not found"}, status=status.HTTP_404_NOT_FOUND)

    # Admin endpoints
    @action(detail=False, methods=['get'], url_path='admin/properties/pending')
    def admin_pending(self, request):
        if not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        qs = Property.objects.filter(status="PENDING")
        serializer = PropertyListSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='admin/properties/(?P<approve_pk>[^/.]+)/approve')
    def admin_approve(self, request, approve_pk=None):
        if not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        prop = self.get_object()
        prop.status = "PUBLISHED"
        prop.published_at = timezone.now()
        prop.save()
        return Response({"status":"approved"})

    @action(detail=True, methods=['post'], url_path='admin/properties/(?P<reject_pk>[^/.]+)/reject')
    def admin_reject(self, request, reject_pk=None):
        if not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        prop = self.get_object()
        prop.status = "REJECTED"
        prop.save()
        return Response({"status":"rejected"})
