<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewTrainingServiceDrawer from '@/views/services/Training/AddNewTrainingServiceDrawer.vue'
import ShowServiceDurations from '@/views/services/Training/ShowServiceDurations.vue'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { useRoute } from 'vue-router'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const status = ref()
const isViewServicesDrawerOpen = ref(false);
const servicesDetailsforProps = ref()
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewTrainingServiceDrawerVisible = ref(false)
const isEditTrainingServiceDrawerVisible = ref(false)
const editTrainingCategoryData = ref(null)
const isDeleteDialogVisible = ref(false)
const trainingServiceIdToDelete = ref(null)
const user_data = ref([])

const route = useRoute()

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
        title: 'Image',
        key: 'avatar',
    },
    {
        title: 'Service Name',
        key: 'serviceName',
    },
    {
        title: 'Created By',
        key: 'user.fullName'
    },
    {
        title: 'Service Duration',
        key: 'serviceDuration',
    },
    {
        title: 'Status',
        key: 'status',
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

const fetchServices = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Training/serviceFacility/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status === 200) {
            users.value = response.data.facilities;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError()
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/Service/Training/serviceFacility/switch/`, {
            id: item.id,
            status: item.status
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            await fetchServices();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError(e)
    }
}

const addNewUser = async trainingFacilityData => {
    userListStore.addUser(trainingFacilityData)
    // refetch User
    await fetchServices()
}

const editTrainingServiceFacilityData = async data => {
    editTrainingCategoryData.value = data
    isAddNewTrainingServiceDrawerVisible.value = true
    isEditTrainingServiceDrawerVisible.value = true
}

const confirmDelete = (id) => {
    trainingServiceIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteTrainingService = async id => {
    if (trainingServiceIdToDelete.value) {
        await axios.post(`/api/auth/Service/Training/serviceFacility/delete/?id=${trainingServiceIdToDelete.value}`, {

        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        ).then(async r => {
            if (r.status === 204) {
                isDeleteDialogVisible.value = false
                handleResponseSuccess(r)
                await fetchServices()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewTrainingService = () => {
    editTrainingCategoryData.value = null
    isAddNewTrainingServiceDrawerVisible.value = true
}

const ShowServiceDurationsFn = (durationsData) => {
    servicesDetailsforProps.value = durationsData;
    isViewServicesDrawerOpen.value = true
}

watch(fetchServices)
watch(isAddNewTrainingServiceDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchServices()
    }
})
watch(isViewServicesDrawerOpen, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchServices();
    }
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Service Facility">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewTrainingService" :disabled="!canCreate">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <template #item.id="{ item }">
                            <span class="text-capitalize font-weight-medium">#{{ item.raw.id }}</span>
                        </template>

                        <!-- User -->
                        <template #item.avatar="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="50" :variant="!item.raw.avatar ? 'tonal' : null"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg
                                        v-if="item.raw.avatar != '' && item.raw.avatar != null && item.raw.avatar != null"
                                        :src="item.raw.avatar" />
                                    <span v-else>{{ avatarText(item.raw.serviceName) }}</span>
                                </VAvatar>
                            </div>
                        </template>

                        <template #item.servicecName="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.servicecName }}</span>
                        </template>

                        <!-- Price -->
                        <template #item.defaultPrice="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.defaultPrice }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.serviceDuration="{ item }">
                            <span class="text-capitalize font-weight-medium">
                            </span>
                            <VTooltip location="top">
                                <template #activator="{ props }">

                                    <VChip class="icon-badge" color="primary" style="margin-left: 45px !important;">
                                        <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                            icon="tabler-eye-filled" @click="ShowServiceDurationsFn(item.raw)"
                                            color="primary">

                                        </VIcon>
                                    </VChip>
                                </template>
                                <span>Click to view Duration details</span>
                            </VTooltip>
                        </template>


                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editTrainingServiceFacilityData(item.raw)">
                                <VIcon color="primary" icon="tabler-edit" />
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

                <!-- 👉 Add New User-->
                <AddNewTrainingServiceDrawer v-if="isAddNewTrainingServiceDrawerVisible"
                    v-model:isDrawerOpen="isAddNewTrainingServiceDrawerVisible"
                    :trainingFacilityData="isEditTrainingServiceDrawerVisible ? editTrainingCategoryData : null"
                    :userId="route.query.userId" @facility-data="addNewUser" />

                <ShowServiceDurations v-if="isViewServicesDrawerOpen"
                    v-model:serviceisDrawerOpen="isViewServicesDrawerOpen"
                    :serviceDurationData="servicesDetailsforProps" :userId="route.query.userId" />
            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this service facility?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteTrainingService">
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

.fontColor {
    color: black
}
</style>
