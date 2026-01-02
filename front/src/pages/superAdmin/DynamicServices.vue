<script setup>
import { requiredValidator } from '@/@core/utils/validators'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewServiceDrawer from '@/views/superAdmin/Services/AddNewServiceDrawer.vue'
import { avatarText } from '@core/utils/formatters'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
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
const route = useRoute()
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewServiceDrawerVisible = ref(false)
const isEditServiceDrawerVisible = ref(false)
const editServiceDetailData = ref()
const ServiceIdToDelete = ref()
const isDeleteDialogVisible = ref(false)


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
        title: 'Service',
        key: 'display',
    },
    {
        title: 'Value',
        key: 'name',
    },
    {
        title: 'Updated At',
        key: 'updated_at',
    },
    {
        title: 'Created At',
        key: 'created_at',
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

const fetchAllDynamicServices = async () => {
    try {
        let data = {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        }
        const response = await axios.post(`/api/auth/dynamic/services/fetchAll/`)
        if (response.status == 200 ?? response.status == 204) {
            users.value = response.data.results;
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
        const response = await axios.post(`/api/auth/dynamic/services/switch/?id=${item.id}`, {
            status: item.status
        });
        if (response.status === 200) {
            handleResponseSuccess(response)
            fetchAllDynamicServices();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError(e)
    }
}

const addNewUser = async servicesData => {
    userListStore.addUser(servicesData)
    // refetch User
    await fetchAllDynamicServices()
}

const confirmDelete = (id) => {
    ServiceIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteCategories = async () => {
    if (ServiceIdToDelete.value) {
        await axios.post(`/api/auth/dynamic/services/delete/?id=${ServiceIdToDelete.value}`, {
            // subcategoryId: categoryIdToDelete.value,
        }).then(async r => {
            if (r.status == 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await fetchAllDynamicServices()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewService = () => {
    editServiceDetailData.value = null
    isEditServiceDrawerVisible.value = false
    isAddNewServiceDrawerVisible.value = true
}

const editService = async data => {
    editServiceDetailData.value = data
    isAddNewServiceDrawerVisible.value = true
    isEditServiceDrawerVisible.value = true
}
watch(fetchAllDynamicServices)
watch(isAddNewServiceDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchAllDynamicServices()
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchAllDynamicServices();
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Services">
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
                            <!-- <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn> -->

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewService">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <template #item.display="{ item }">
                            <VTooltip location="top">
                                <template #activator="{ props }">
                                    <VChip label color="primary" v-bind="props">
                                        <RouterLink
                                            :to="{ name: 'superAdmin-DynamicChildServices', query: { id: item.raw.id } }"
                                            class="text-capitalize font-weight-medium">
                                            {{ item.raw.display }}
                                        </RouterLink>
                                    </VChip>
                                </template>
                                View Sub-Services
                            </VTooltip>
                        </template>

                        <!-- Created At -->
                        <template #item.created_at="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.created_at) }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.updated_at="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updated_at) }}</span>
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

                            <IconBtn @click="editService(item.raw)">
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

                <AddNewServiceDrawer v-if="isAddNewServiceDrawerVisible"
                    v-model:isDrawerOpen="isAddNewServiceDrawerVisible"
                    :ServiceEditData="isEditServiceDrawerVisible ? editServiceDetailData : null"
                    @service-data="addNewUser" :userId="route.query.userId" />

            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this Service?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteCategories">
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
    inline-size: 20rem !important;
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
