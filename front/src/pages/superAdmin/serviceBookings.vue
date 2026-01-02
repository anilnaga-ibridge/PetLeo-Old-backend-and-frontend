<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { fetchAllMainServicesList } from '@/apiServices/StaticServices/api'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import axios from '@axios'
import { avatarText } from '@core/utils/formatters'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'


const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedCustomer = ref()
const selectedService = ref()
const selectedEmp = ref()
const selectedStatus = ref()
const selectedPaymentStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const serviceBookingIdTodelete = ref(null)
const serviceNameToDeleteBooking = ref(null)
const isDeleteDialogVisible = ref(false)
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const services = ref()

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
        title: 'User',
        key: 'userDetail',
    },
    {
        title: 'Customer Name',
        key: 'customerDetail',
    },
    {
        title: 'Pet Name',
        key: 'petDetail.petName',
    },
    {
        title: 'Pet Breed',
        key: 'petDetail',
    },
    {
        title: 'Service',
        key: 'service'
    },
    {
        title: 'Price',
        key: 'price'
    },
    {
        title: 'Employee',
        key: 'employeeDetail.fullName'
    },
    {
        title: 'Updated At',
        key: 'updatedAt'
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



const FetchStaticServices = async () => {
    try {

        const response = await fetchAllMainServicesList()
        if (response.status === 200) {
            services.value = response.data
        }
    } catch (error) {
        console.log(error);

    }
}

const fetchAllServiceBookings = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/allServicesBookings/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            service: selectedService.value,
            customer: selectedCustomer.value,
            paymentStatus: selectedPaymentStatus.value,
            employee: selectedEmp,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json"
            //     }
            // }
        );
        if (response.status === 200) {
            users.value = response.data.bookings;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }

        // totalUsers.value = data.count;
    } catch (error) {
        console.error('Error fetching filtered users:', error);
        handleResponseError(error)
    }
};

const confirmDelete = (item) => {

    serviceBookingIdTodelete.value = item.id
    serviceNameToDeleteBooking.value = item.service
    isDeleteDialogVisible.value = true
}

const deleteServiceBooking = async () => {
    await axios.post(`/api/auth/SuperAdmin/allServicesBookings/delete/`, {
        service_name: serviceNameToDeleteBooking.value,
        id: serviceBookingIdTodelete.value,
    },
        // {
        //     headers: {
        //         // Authorization: `Bearer ${accessToken}`,
        //         "Content-Type": "application/json"
        //     }
        // }
    ).then(async r => {
        if (r.status === 204) {
            isDeleteDialogVisible.value = false
            await fetchAllServiceBookings()
            handleResponseSuccess(r)
        }
    })
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    const previousSelectedPaymentStatus = item.selectedPaymentStatus;
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/allServicesBookings/switch/`, {
            service_name: item.service,
            id: item.id,
            status: item.status,
            paymentStatus: item.paymentStatus
        },
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json"
            //     }
            // }
        );
        if (response.status === 200) {
            await fetchAllServiceBookings();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        item.paymentStatus = previousSelectedPaymentStatus
        handleResponseError(e)
    }
}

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
watch(FetchStaticServices)
watchEffect(fetchAllServiceBookings)
watch([searchQuery, selectedCustomer, selectedEmp, selectedPaymentStatus, selectedService, selectedStatus, options], () => {
    fetchAllServiceBookings()
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Bookings">
                    <!-- 👉 Filters -->
                    <VCardText>
                        <VRow>
                            <!-- 👉 Select Role -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedService" label="Select Service" :items="services"
                                    item-title="display" item-value="name" clearable clear-icon="tabler-x" />
                            </VCol>
                            <!-- 👉 Select Plan -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedPaymentStatus" label="Select Payment Status"
                                    :items="paymentStatusOptions" clearable clear-icon="tabler-x" />
                            </VCol>
                            <!-- 👉 Select Status -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedStatus" label="Select Status" :items="statusOptions"
                                    clearable clear-icon="tabler-x" />
                            </VCol>
                        </VRow>
                    </VCardText>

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
                            <div style="inline-size: 10rem !important; margin-left: 217px !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">

                                Export
                            </VBtn>

                            <!-- 👉 Add user button -->
                            <!-- <VBtn prepend-icon="tabler-plus" @click="isAddNewUserDrawerVisible = true">
                                Add New User
                            </VBtn> -->
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">
                        <!-- User -->
                        <!-- <template #item.user="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.customerDetail.avatar ? 'tonal' : undefined"
                                    :color="!item.raw.customerDetail.avatar ? resolveUserRoleVariant(item.raw.role).color : undefined"
                                    class="me-3">
                                    <VImg v-if="item.raw.customerDetail.avatar" :src="item.raw.customerDetail.avatar" />
                                    <span class="" v-else>{{ avatarText(item.raw.customerDetail.fullName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <RouterLink :to="{ name: 'apps-user-view-id', params: { id: item.raw.id } }"
                                            class="font-weight-medium user-list-name">
                                            {{ item.raw.customerDetail.fullName }}
                                        </RouterLink>
                                    </h6>

                                    <span class="text-sm text-medium-emphasis">@{{ item.raw.customerDetail.email
                                        }}</span>
                                </div>
                            </div>
                        </template> -->

                        <template #item.userDetail="{ item }">
                            <VChip label class="text-capitalize font-weight-medium" color="info">{{
                                item.raw.userDetail.fullName }}</VChip>
                        </template>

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

                        <template #item.petDetail.petName="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.petDetail.petName }}</span>
                        </template>

                        <!-- 👉 pet details -->
                        <template #item.petDetail="{ item }">
                            <div class="d-flex align-center">
                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        {{ item.raw.petDetail.breed_details.breed }}
                                    </h6>

                                    <span class="text-sm text-medium-emphasis">{{
                                        item.raw.petDetail.breed_details.petType.name
                                        }}</span>
                                </div>
                            </div>
                        </template>
                        <!-- Plan -->
                        <template #item.service="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.service }}</span>
                        </template>

                        <!-- Plan -->
                        <template #item.price="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.price }}</span>
                        </template>

                        <!-- Plan -->
                        <template #item.employeeDetail="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.fullName }}</span>
                        </template>

                        <!-- Plan -->
                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt) }}</span>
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
                                {{ item.raw.paymentStatus.toUpperCase() }}
                            </VChip>
                            <AppSelect v-else v-model="item.raw.paymentStatus"
                                @update:model-value="switchStatus(item.raw)" :items="paymentStatusOptions"
                                item-title="title" item-value="value">
                            </AppSelect>
                        </template>


                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <!-- <IconBtn>
                                <VIcon icon="tabler-edit" />
                            </IconBtn> -->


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
                    <VBtn color="error" text @click="deleteServiceBooking">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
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

.icongreen {
    // color: rgb(10, 241, 10)
    color: #28C76F !important;
}

.iconred {
    color: red !important;
}

.dropdown {
    width: 150px !important;
}
</style>
