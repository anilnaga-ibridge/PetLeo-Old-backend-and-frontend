<script setup>
import AppSelect from '@/@core/components/app-form-elements/AppSelect.vue'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import { deleteBoardingBooking } from '@/apiServices/Boarding/api'
import { fetchAllCustomers } from '@/apiServices/Customer&Pets/api'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import UserProfileAndPlanChecking from '@/views/serviceProvider/UserProfileAndPlanChecking.vue'
import SelectBoarderCustomerDrawer from '@/views/services/Boarding/selectBoarderCustomerDrawer.vue'
import axios from '@axios'
import { avatarText } from '@core/utils/formatters'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const isDeleteDialogVisible = ref(false)
const boardingBookingIdToDelete = ref(null)
const isaddBoardingBookingDrawerVisible = ref(false)
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const route = useRoute()

const props = defineProps({
    propsData: {
        // required: true,
        type: String,
    }
})

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create');
const canEdit = hasPermission('edit');
const canDelete = hasPermission('delete');
const canViewOnly = hasPermission('viewOnly');
const canViewGlobally = hasPermission('viewGlobally');

const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

// Headers
const headers = [
    {
        title: 'ID',
        key: 'id',
    },
    {
        title: 'Customer Name',
        key: 'customerDetail',
    },
    {
        title: 'Pet Name',
        key: 'petDetail.breed_details',
    },
    {
        title: 'Pet Detail',
        key: 'petDetail',
    },

    {
        title: 'Drop off Date & Time',
        key: 'booking_end',
    },
    {
        title: 'Pickup Date & Time',
        key: 'booking_start',
    },
    {
        title: 'Price',
        key: 'price',
    },
    {
        title: 'Boarder',
        key: 'serviceProvider_detail',
    },
    {
        title: 'Updated At',
        key: 'updatedAt',
    },
    {
        title: 'Status',
        key: 'status',
    },
    {
        title: 'Payment Status',
        key: 'paymentStatus',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

const statusOptions = [
    {
        title: 'Pending',
        value: 'pending',
    },
    {
        title: 'Confirmed',
        value: 'confirmed',
    },
    {
        title: 'In Progress',
        value: 'in_progress',
    },
    {
        title: 'Completed',
        value: 'completed',
    },
    {
        title: 'Rejected',
        value: 'rejected',
    },
]

const paymentStatusOptions = [
    {
        title: 'Pending',
        value: 'pending',
    },
    {
        title: 'Paid',
        value: 'paid',
    }
]

const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status

    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
    // Extract the success message from the response if available
    const successMessage = response.data?.message || 'Operation completed successfully.';

    // Update the snackbar message with the success message
    snacMsg.value = successMessage;
    isSnackbarVisible.value = true;  // Show the snackbar
    snackbarColor.value = 'success';  // Set the snackbar to display success styling
}

const addBoardingBooking = userData => {
    userListStore.addUser(userData)
}

const confirmDelete = (id) => {
    boardingBookingIdToDelete.value = id
    isDeleteDialogVisible.value = true
}


// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');

if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);

} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}


const deleterBoardingBookingapi = async () => {
    try {
        const response = await deleteBoardingBooking(boardingBookingIdToDelete.value, route.query.userId, {},

            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status == 204) {
            handleResponseSuccess(response)
            isDeleteDialogVisible.value = false
            await fetchAllBoardBookList();
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const addNewBooking = async () => {
    try {
        const response = await fetchAllCustomers(route.query.userId);
        if (response.status == 200) {
            isaddBoardingBookingDrawerVisible.value = true;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)

    };

}

const fetchAllBoardBookList = async () => {

    try {
        let userId = null;
        let role_id = null;

        if (appConfig.user_role === 'subuser') {
            userId = appConfig.SUBUSER_ID;
            role_id = appConfig.role_id;

        } else {
            userId = appConfig.USER_ID;

        }
        const response = await axios.post(`/api/auth/Service/Boarding/Booking/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
            userId: userId,
            role_id: role_id
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status === 200) {
            users.value = response.data.bookings;

            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}


const switchStatus = async (item) => {
    const previousStatus = item.status;
    const previousPaymentStatus = item.paymentStatus;
    try {
        const response = await axios.post(`/api/auth/Service/Boarding/Booking/switch/?userId=${route.query.userId ?? appConfig.USER_ID}`, {
            bookingId: item.id,
            status: item.status,
            paymentStatus: item.paymentStatus,
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            await fetchAllBoardBookList()
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        item.paymentStatus = previousPaymentStatus;
        handleResponseError(e)
    }
}

watch(fetchAllBoardBookList)

watch(isaddBoardingBookingDrawerVisible, (newValue, oldValue) => {
    if (newValue != oldValue) {
        fetchAllBoardBookList()
    }
})

watch([searchQuery, selectedRole, selectedPlan, selectedStatus, options], () => {
    fetchAllBoardBookList()
})
</script>

<template>
    <section>
       
        <VRow>
            <VCol cols="12">
                <VCard title="Boarding Bookings">

                    <VDivider />

                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 6.25rem !important;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>

                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            <!-- 👉 Search  -->
                            <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn>

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewBooking" :disabled="!canCreate">
                                Add New Booking
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <!--Booking ID -->
                        <template #item.id="{ item }">
                            <span class="text-capitalize font-weight-medium">#{{ item.raw.id }}</span>
                        </template>

                        <!-- Customer -->
                        <template #item.customerDetail="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.customerDetail.avatar ? 'tonal' : null"
                                    :color="item.raw.customerDetail.is_verified ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.customerDetail.avatar" :src="item.raw.customerDetail.avatar" />
                                    <span v-else>{{ avatarText(item.raw.customerDetail.fullName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ item.raw.customerDetail.fullName }}
                                    </h6>
                                    <span class="text-sm text-medium-emphasis">{{ item.raw.customerDetail.email
                                        }}</span>
                                </div>
                            </div>
                        </template>

                        <!-- Pet Name -->
                        <template #item.petDetail="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.petDetail.avatar ? 'tonal' : null"
                                    :color="item.raw.petDetail.status ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.petDetail.avatar" :src="item.raw.petDetail.avatar" />
                                    <span v-else>{{ avatarText(item.raw.petDetail.petName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ item.raw.petDetail.petName }}
                                    </h6>
                                </div>
                            </div>
                        </template>

                        <!-- Pet Details -->
                        <template #item.petDetail.breed_details="{ item }">
                            <div class="d-flex align-center">
                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ item.raw.petDetail.breed_details.breed }}
                                    </h6>
                                    <span class="text-sm text-medium-emphasis">{{
                                        item.raw.petDetail.breed_details.petType.name }}</span>
                                </div>
                            </div>
                        </template>


                        <!-- Drop off Date & Time -->
                        <template #item.booking_end="{ item }">
                            <div class="d-flex align-center">
                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ convertToReadableDate(item.raw.booking_end) }}
                                    </h6>
                                </div>
                            </div>
                        </template>

                        <!-- Pickiup Date & Time -->
                        <template #item.booking_start="{ item }">
                            <div class="d-flex align-center">
                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ convertToReadableDate(item.raw.booking_start) }}
                                    </h6>
                                </div>
                            </div>
                        </template>

                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt)
                                }}</span>
                        </template>

                        <template #item.serviceProvider_detail="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.serviceProvider_detail.avatar ? 'tonal' : null"
                                    :color="item.raw.serviceProvider_detail.is_verified ? 'success' : 'error'"
                                    class="me-3">
                                    <VImg v-if="item.raw.serviceProvider_detail.avatar"
                                        :src="item.raw.serviceProvider_detail.avatar" />
                                    <span v-else>{{ avatarText(item.raw.serviceProvider_detail.fullName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ item.raw.serviceProvider_detail.fullName }}
                                    </h6>

                                    <span class="text-sm text-medium-emphasis">@{{ item.raw.serviceProvider_detail.email
                                        }}</span>
                                </div>
                            </div>
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <AppSelect class="dropdown" v-model="item.raw.status"
                                @update:model-value="switchStatus(item.raw)" :items="statusOptions" item-title="title"
                                item-value="value">
                            </AppSelect>
                        </template>

                        <!-- Payment Status -->
                        <template #item.paymentStatus="{ item }">
                            <VChip v-if="item.raw.paymentStatus === 'paid'" color="success" size="small" label
                                class="text-capitalize">
                                {{ item.raw.paymentStatus }}
                            </VChip>
                            <AppSelect v-else v-model="item.raw.paymentStatus"
                                @update:model-value="switchStatus(item.raw)" :items="paymentStatusOptions"
                                item-title="title" item-value="value">
                            </AppSelect>
                        </template>

                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>
                        </template>

                        <!-- pagination -->
                        <template #bottom>
                            <VDivider />
                            <div
                                class="d-flex align-center justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                                <p class="text-sm text-disabled mb-0">
                                    {{ paginationMeta(options, totalUsers) }}
                                </p>

                                <VPagination v-model="options.page"
                                    :length="Math.ceil(totalUsers / options.itemsPerPage)"
                                    :total-visible="$vuetify.display.xs ? 1 : Math.ceil(totalUsers / options.itemsPerPage)">
                                    <template #prev="slotProps">
                                        <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                            Previous
                                        </VBtn>
                                    </template>

                                    <template #next="slotProps">
                                        <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                            Next
                                        </VBtn>
                                    </template>
                                </VPagination>
                            </div>
                        </template>
                    </VDataTableServer>
                    <!-- SECTION -->
                </VCard>

                <!-- 👉 Add New User -->
                <SelectBoarderCustomerDrawer v-if="isaddBoardingBookingDrawerVisible"
                    v-model:isDrawerOpen="isaddBoardingBookingDrawerVisible" @user-data="addBoardingBooking"
                    :userId="route.query.userId" />

            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this boarder?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleterBoardingBookingapi">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div class="text-center">
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary"
                    @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>
</template>

<style lang="scss">
.app-user-search-filter {
    inline-size: 31.6rem !important;
}

.text-capitalize {
    text-transform: capitalize;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity));
}

.dropdown {
    width: 150px;
}
</style>
