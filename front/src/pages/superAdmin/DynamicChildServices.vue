<script setup>
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import { paginationMeta } from '@/@fake-db/utils'
// import { convertToReadableDate } from '@/dateTimeHelpers'
// import appConfig from '@/ChildServices/appConfig'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import AddNewChildServiceDrawer from '@/views/superAdmin/Services/AddNewChildServiceDrawer.vue'
import { convertToReadableDate } from '@/dateTimeHelpers'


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
const isAddNewChildServiceDrawerVisible = ref(false)
const isEditChildServiceDrawerVisible = ref(false)
const editChildServiceDetailData = ref()
const childServiceIdToDelete = ref()
const isDeleteDialogVisible = ref()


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
        title: 'Sub-Service Name',
        key: 'name',
    },
    {
        title: 'Value',
        key: 'value',
    },
    {
        title: 'Service',
        key: 'service.display'
    },
    {
        title: 'Updated At',
        key: 'updated_at',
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

const fetchAllChildServices = async () => {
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
        const response = await axios.post(`/api/auth/dynamic/services/child/fetchByService/?service=${route.query.id}`, data)
        if (response.status == 200 ?? response.status == 204) {
            users.value = response.data.results;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/dynamic/services/child/switch/?id=${item.id}`, {
            status: item.status
        });
        if (response.status === 200) {
            handleResponseSuccess(response)
            fetchAllChildServices();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError(e)
    }
}

const addNewUser = async childServiceData => {
    userListStore.addUser(childServiceData)
    // refetch User
    await fetchAllChildServices()
}

const confirmDelete = (id) => {
    childServiceIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteCategories = async id => {
    if (childServiceIdToDelete.value) {
        await axios.post(`/api/auth/dynamic/services/child/delete/?id=${childServiceIdToDelete.value}`, {
        }).then(async r => {
            if (r.status == 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await fetchAllChildServices()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewChildService = () => {
    editChildServiceDetailData.value = null
    isEditChildServiceDrawerVisible.value = false
    isAddNewChildServiceDrawerVisible.value = true
}

const editChildService = async data => {
    editChildServiceDetailData.value = data
    isAddNewChildServiceDrawerVisible.value = true
    isEditChildServiceDrawerVisible.value = true
}
watch(fetchAllChildServices)
watch(isAddNewChildServiceDrawerVisible, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchAllChildServices()
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchAllChildServices();
})
</script>

<template>
    <section>

        <VRow>
            <VCol cols="12">
                <div class="mb-3">
                    <VBtn @click="$router.go(-1)" color="primary">
                        <VIcon start icon="tabler-arrow-left" />
                        Back
                    </VBtn>
                </div>
                <!-- <VIcon class="font-weight-bold" @click="$router.go(-1)" icon="tabler-chevrons-left" size="25"/>Back -->

                <VCard title="Sub-services">
                    <!-- <Vcol class="d-flex mt-4 mx-3 font-weight-bold" cols="12">Sub Services</Vcol> -->

                    <!-- <VCardTitle class="d-flex align-center gap-3 demo-space-x"> -->
                    <!-- Back Button -->
                    <!-- <VBtn @click="$router.go(-1)" size="38"> -->
                    <!-- </VBtn> -->

                    <!-- </VCardTitle> -->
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

                        <div class="app-user-search-filter d-flex align-center gap-4 mr-203">
                            <!-- 👉 Search  -->
                            <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <!-- <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn> -->

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewChildService">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <!-- Name -->
                        <template #item.name="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.name }}</span>
                        </template>

                        <template #item.service="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.display }}</span>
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

                            <IconBtn @click="editChildService(item.raw)">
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

                <AddNewChildServiceDrawer v-if="isAddNewChildServiceDrawerVisible"
                    v-model:isDrawerOpen="isAddNewChildServiceDrawerVisible"
                    :childServicesData="isEditChildServiceDrawerVisible ? editChildServiceDetailData : null"
                    @childService-data="addNewUser" :userId="route.query.userId" />

            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this category?</VCardText>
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
