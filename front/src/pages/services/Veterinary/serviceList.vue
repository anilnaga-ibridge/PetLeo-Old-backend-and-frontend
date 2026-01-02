<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewVeterinaryServiceDrawer from '@/views/services/Veterinary/AddNewVeterinaryServiceDrawer.vue'
import AddUpdateStaffDrawer from '@/views/services/Veterinary/AddUpdateStaffDrawer.vue'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import { useDisableLogic } from '@/services/coreValidators'

const { isDisable } = useDisableLogic()
const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewVetServiceFacilityDrawerVisible = ref(false)
const isEditVetServiceFacilityDrawerVisible = ref(false)
const editVetServiceFacilityData = ref(null)
const isDeleteDialogVisible = ref(false)
const vetServiceFacilityIdToDelete = ref(null)
const servicesChoiceData = ref([]);
const categoryChoiceData = ref([]);
const isAddUpdateStaffDrawerVisible = ref(false)
const serviceData = ref()

const route = useRoute()

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create')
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
        key: 'serviceImage',
    },
    {
        title: 'Service Name',
        key: 'serviceName',
    },
    {
        title: 'Default Price',
        key: 'defaultPrice',
    },
    {
        title: 'Service Duration',
        key: 'serviceDuration',
    },
    {
        title: 'Category',
        key: 'categoryData',
    },
    {
        title: 'Staff',
        key: 'staff',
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
        const response = await axios.post(`/api/auth/Service/Veterinary/service/fetchAll/`, {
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
            users.value = response.data.serviceFacilities;

            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError()
    }
}

const fetchAllCategories = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/Category/fetchAll/`, {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status == 200) {
            servicesChoiceData.value = response.data
        }
    } catch (error) {
        console.error(error);
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        item.status = !item.status;
        const response = await axios.post(`/api/auth/Service/Veterinary/service/switch/`, {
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
        handleResponseError(e);
        // Optionally, show an error message
        // snacMsg.value = 'Error updating the status! Please try again.'
        // snackbarColor.value = 'error'
        // isSnackbarVisible.value = true
    }
}

const addNewUser = async vetServiceFacilityData => {
    userListStore.addUser(vetServiceFacilityData)
    // refetch User
    await fetchServices()
}

const editServiceFacility = async data => {
    editVetServiceFacilityData.value = data
    isAddNewVetServiceFacilityDrawerVisible.value = true
    isEditVetServiceFacilityDrawerVisible.value = true
}

const confirmDelete = (id) => {
    vetServiceFacilityIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteServiceFacility = async id => {
    if (vetServiceFacilityIdToDelete.value) {
        await axios.post(`/api/auth/Service/Veterinary/service/delete/?id=${vetServiceFacilityIdToDelete.value}`, {
            // id: vetServiceFacilityIdToDelete.value,

        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        ).then(async r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await fetchServices()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewServiceFacility = () => {
    editVetServiceFacilityData.value = null
    isAddNewVetServiceFacilityDrawerVisible.value = true
}

const addUpdateStaff = (staffData) => {
    serviceData.value = staffData;
    isAddUpdateStaffDrawerVisible.value = true
}

watch(fetchServices)
watch(isAddNewVetServiceFacilityDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchServices()
    }
})
watch(isAddUpdateStaffDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchServices();
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchServices()
})
fetchAllCategories()

// const isDisable = ref(false)

// const ToDisableMethod = () => {
//     isDisable.value = appConfig.user_role === 'individual'
// }

// // Run it on mounted or when needed
// onMounted(() => {
//     ToDisableMethod()
// })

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
                            <VBtn prepend-icon="tabler-plus" @click="addNewServiceFacility" :disabled="!canCreate">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />
                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">
                        <!-- User -->
                        <template #item.serviceImage="{ item }">
                            <div class="d-flex text-center">
                                <VAvatar size="50" :variant="!item.raw.serviceImage ? 'tonal' : null"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg
                                        v-if="item.raw.serviceImage != '' && item.raw.serviceImage != null && item.raw.serviceImage != null"
                                        :src="item.raw.serviceImage" />
                                    <span v-else>{{ avatarText(item.raw.serviceName) }}</span>
                                </VAvatar>
                            </div>
                        </template>

                        <template #item.servicecName="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.servicecName }}</span>
                        </template>

                        <!-- Price -->
                        <template #item.defaultPrice="{ item }">
                            <div class="text-center">
                                <span class="text-capitalize font-weight-medium">{{ item.raw.defaultPrice }}</span>
                            </div>
                        </template>

                        <!--Updated At -->
                        <template #item.serviceDuration="{ item }">
                            <div class="text-center">
                                <span class="text-capitalize  font-weight-medium serviceDuration">{{
                                    item.raw.serviceDuration }} minutes</span>
                            </div>
                        </template>

                        <!--category -->
                        <template #item.categoryData="{ item }">
                            <div class="text-center">
                                <span class="text-capitalize font-weight-medium">{{ item.raw.categoryName
                                }}</span>
                            </div>
                        </template>

                        <!--Updated At -->
                        <!-- <template #item.staff="{ item }">
                            <div>
 <span class="text-capitalize font-weight-medium" >
                                {{ item.raw.staff?.length }}
                            </span>&nbsp;
                            <VTooltip location="top">
                                <template #activator="{ props }">
                                    <VChip class="icon-badge" color="primary">
                                        <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                            icon="tabler-square-rounded-plus-filled" @click="addUpdateStaff(item.raw)"
                                            color="primary">

                                        </VIcon>
                                    </VChip>

                                </template>
                                <span>Assign Staff to Service</span>
                            </VTooltip>
                            </div>
                           
                        </template> -->

                        <template #item.staff="{ item }">
                            <div :class="{ 'opacity-50 pointer-events-none': isDisable }">
                                <span class="text-capitalize font-weight-medium">
                                    {{ item.raw.staff?.length }}
                                </span>&nbsp;

                                <VTooltip v-if="!isDisable" location="top">
                                    <template #activator="{ props }">
                                        <VChip class="icon-badge" color="primary">
                                            <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                                icon="tabler-square-rounded-plus-filled"
                                                @click="addUpdateStaff(item.raw)" color="primary" />
                                        </VChip>
                                    </template>
                                    <span>Assign Staff to Service</span>
                                </VTooltip>

                                <!-- Tooltip removed when disabled -->
                                <VChip v-else class="icon-badge" color="grey">
                                    <VIcon class="text-capitalize font-weight-medium"
                                        icon="tabler-square-rounded-plus-filled" color="grey" />
                                </VChip>
                            </div>
                        </template>


                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)"
                                :disabled="!canEdit" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editServiceFacility(item.raw)" :disabled="!canEdit">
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
                <AddNewVeterinaryServiceDrawer v-if="isAddNewVetServiceFacilityDrawerVisible"
                    v-model:isDrawerOpen="isAddNewVetServiceFacilityDrawerVisible"
                    :vetServiceFacilityData="isEditVetServiceFacilityDrawerVisible ? editVetServiceFacilityData : null"
                    :categories="servicesChoiceData" @facility-data="addNewUser" :userId="route.query.userId" />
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
                    <VBtn color="error" text @click="deleteServiceFacility">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>
        <AddUpdateStaffDrawer v-if="isAddUpdateStaffDrawerVisible" v-model:isDrawerOpen="isAddUpdateStaffDrawerVisible"
            :serviceData="serviceData" :userId="route.query.userId" />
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
