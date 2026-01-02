<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import appConfig from '@/services/appConfig';
import SelectBoardingCustomerDrawer from '@/views/services/Boarding/selectBoarderCustomerDrawer.vue';
import axios from 'axios';
import { ref, watch } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';
import AppSearchHeaderBg from '@images/pages/app-search-header-bg.png'

const route = useRoute()
const props = defineProps({
    isNewPetDrawerOpen: {
        type: Boolean,
        required: true,
    },
    customerData: {
        required: true,
        type: String,
    },
    editPetData: {
        required: true,
        type: String,
    },
    userId: {
        required: true,
        type: String
    }
})

console.log('props.customerData:', props.customerData);
console.log('props.editPetData:', props.editPetData);


const emit = defineEmits([
    'update:isNewPetDrawerOpen',
    'userData',
    'customerData'
])

const weightUnitItems = ref(['kg', 'g', 'mg'])
const heightUnitItems = ref(['cm', 'm', 'ft'])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const userData = ref();
const isUpdate = ref(false)
const petName = ref(props.customerData ? props.customerData.petName : '');
const petType = ref(props.customerData ? props.customerData.petType_details?.id : '');
const owner = ref(props.customerData ? props.customerData.fullName : '');
const gender = ref('');
const breed = ref(props.customerData ? props.customerData.breed_details?.id : '');
const dateOfBirth = ref(props.customerData ? props.customerData.dateOfBirth : '');
const age = ref(props.customerData ? props.customerData.age : '');
const weight = ref(props.customerData ? props.customerData.weight : '');
const weightUnit = ref(props.customerData ? props.customerData.weightUnit : '');
const height = ref(props.customerData ? props.customerData.height : '');
const heightUnit = ref(props.customerData ? props.customerData.heightUnit : '');
const additionalInfo = ref(props.customerData ? props.customerData.additionalInfo : '');
const status = ref(true);
const isSelectBoardingCustomerDrawer = ref(false)

const petTypeItems = ref([
    // 'Dog', 'Cat', 'Bird', 'Rabbit', 'Ferrets', 'Pigs', 'Gerbils',
    // 'Hamsters', 'Chinchillas', 'Rats', 'Mice', 'Guinea_Pig',
    // 'Reptiles', 'Aquatic', 'Squirrel', 'Horse'
]);

const breedOptions = {
    // Dog: ['Affenpinscher', 'Afghan Hound', 'Airedale Terrier', 'Akita', 'Alaskan Malamute', 'American Cocker Spaniel', 'Aspin Dog', 'Australian Cattle Dog', 'Australian Kelpie',
    //     'Australian Shepherd', 'Australian Silky Terrier', 'Australian Stumpy Tail Cattle Dog', 'Australian Terrier', 'Basenji', 'Basset Fauve De Bretagne',
    //     'Basset Hound', 'Beagle', 'Bearded Collie', 'Bedlington Terri', 'Belgian Malinois', 'Belgian Shepherd', 'Bernese Mountain Dog', 'Bichon Frise', 'Bloodhound', 'Border Collie',
    //     'Border Terrier', 'Borzoi', 'Boston Terrier', 'Bouvier Des Flandres', 'Boxer', 'Briard', 'British Bulldog', 'Brittany', 'Bull Terrier', 'Bullmastiff', 'Cairn Terrier', 'Bulldog',
    //     'Cavalier King Charles Spaniel', 'Chesapeake Bay Retriever', 'Chihuahua', 'Chinese Crested Dog', 'Chow Chow', 'Clumber Spaniel', 'Cocker Spaniel', 'Collie',
    //     'Curly Coated Retriever', 'Dachshund', 'Dalmatian', 'Dandie Dinmont Terrier', 'Deerhound', 'Dobermann', 'Dogue De Bordeaux', 'English Setter',
    //     'English Springer Spaniel', 'English Toy Terrier', 'Field Spaniel', 'Finnish Spitz', 'Flat Coated Retriever', 'Fox Terrier', 'Foxhound', 'French Bulldog',
    //     'German Shepherd', 'German Short-Haired Pointer', 'German Wirehaired Pointer', 'Golden Retriever', 'Gordon Setter', 'Great Dane', 'Greyhound', 'Griffon Bruxellois', 'Hungarian Vizsla',
    //     'Irish Setter', 'Irish Terrier', 'Irish Water Spaniel', 'Irish Wolfhound', 'Italian Greyhound', 'Jack Russell', 'Japanese Chin', 'Japanese Spitz', 'Keeshond',
    //     'King Charles Spaniel', 'Labrador', 'Labrador Retriever Dog', 'Lakeland Terrier', 'Lhasa Apso', 'Lowchen', 'Maltese', 'Maremma Sheepdog', 'Mastiff',
    //     'Miniature Pinscher', 'Munsterlander', 'Newfoundland', 'Norfolk Terrier', 'Norwich Terrier', 'Nova Scotia Duck Tolling Retriever', 'Old English Sheep Dog',
    //     'Papillon', 'Pekingese', 'Petit Basset Griffon Vendéen', 'Pharaoh Hound', 'Pointer', 'Pomeranian', 'Poodle', 'Portuguese Water Dog', 'Pug', 'Puli',
    //     'Pyrenean Mountain Dog', 'Rhodesian Ridgeback', 'Rottweiler', 'Saint Bernard', 'Saluki', 'Samoyed', 'Schipperke', 'Schnauzer', 'Scottish Terrier',
    //     'Sealyham Terrier', 'Shar Pei', 'Shetland Sheepdog', 'Shih Tzu', 'Siberian Husky', 'Skye Terrier', 'Soft Coated Wheaten Terrier', 'Staffordshire Bull Terrier',
    //     'Sussex Spaniel', 'Swedish Vallhund', 'Tibetan Spaniel', 'Tibetan Terrier', 'Weimaraner', 'Welsh Corgi', 'Welsh Springer Spaniel', 'West Highland White Terrier', 'Whippet', 'Yorkshire Terrier'],
    // Cat: ['Abyssinian', 'American Bobtail', 'American Curl', 'American Wirehair', 'American Shorthair', 'Balinese-Javanese', 'Balinese', 'Bengal Cat', 'Birman Cat', 'Bombay Cat', 'British Shorthair Cat', 'Burmese Cat', 'Chartreux Cat', 'Cornish Rex Cat', 'Devon Rex Cat', 'Egyptian Mau Cat', 'European Burmese Cat', 'Exotic Shorthair Cat', 'Havana Brown Cat',
    //     'Himalayan Cat', 'Japanese Bobtail Cat', 'Korat Cat', 'LaPerm Cat', 'Maine Coon Cat', 'Manx Cat', 'Munchkin Cat', 'Norwegian Forest Cat', 'Ocicat Cat', 'Oriental Cat', 'Persian Cat', 'Peterbald Cat', 'Pixiebob Cat', 'Ragamuffin Cat', 'Ragdoll Cat', 'Russian Blue Cat', 'Savannah Cat', 'Scottish Fold Cat', 'Selkirk Rex Cat', 'Siamese Cat', 'Siberian Cat',
    //     'Singapura Cat', 'Somali Cat', 'Sphynx Cat', 'Tonkinese Cat', 'Toyger Cat', 'Turkish Angora Cat', 'Turkish Van Cat'],
    // Bird: ['The African grey parrot', 'Amazon parrot', 'The blue-crowned conure', 'Bourke’s parrot', 'Caique', 'Canary-winged parakeet', 'Cockatoo', 'Crimson rosella', 'Diamond dove', 'Dove', 'Finch', 'Goffin’s Cockatoo', 'Gouldian finch', 'The green-winged macaw', 'Hyacinth macaw', 'Jenday conure', 'Lineolated parakeet', 'Lovebird', 'Meyer’s parrot',
    //     'Orange-Winged Amazon Parrot', 'Pacific parrotlets', 'Parrotlet', 'Pionus parrot', 'Psittacula', 'Rainbow Lory', 'Red-Factor Canary', 'Rosella', 'Scarlet-chested parakeet', 'Society finche', 'Sun Conure', 'Vasa parrot', 'Yellow-collared macaw', 'Zebra finch', 'Alexandrine parakeet', 'Blue-and-gold macaw', 'Blue-headed Pionus', 'Budgie(Paraakeet)',
    //     'Canary', 'Cockatiel', 'Concure', 'Derbyan Parakeet', 'Double Yellow-Headed Amazon Parrot', 'Eclectus', "Fisher's Lovebird", 'Golden-Mantled Rosella', 'Green-Cheeked Concure', "Hahn's Macaw", 'Indian Ring-Necked Parakeet', 'Lilac-Crowned Amazon', 'Lory', 'Macaw', 'Moluccan Cockatoo', 'Owl Finch', 'Parrot', 'Peach-Faced Lovebird', 'Poicephalus', 'Quaker',
    //     'Parakeet', 'Red Lory', 'Ring-Necked Dove', 'Scarlet Macaw', 'Senegal Parrot', 'Song Canary', 'Umberella Cockatoo', 'White-Capped Pionus', 'White-Capped Pionus', 'Yellow-Naped Amazon Parrot'],
    // Rabbit: ['Holland Lop', 'Netherland Dwarf'],
    // Ferrets: ['Standard', 'Sable', 'Albino'],
    // Pigs: ['Vietnamese', 'Miniature'],
    // Gerbils: ['Mongolian'],
    // Hamsters: ['Syrian', 'Dwarf'],
    // Chinchillas: ['Standard', 'White'],
    // Rats: ['Fancy', 'Hairless'],
    // Mice: ['Fancy', 'Petite'],
    // Guinea_Pig: ['Abyssinian', 'Peruvian'],
    // Reptiles: ['Bearded Dragon', 'Gecko'],
    // Aquatic: ['Goldfish', 'Betta', 'Guppy', 'Turtle', 'Neon Tetra'],
    // Squirrel: ['Eastern Gray', 'Red', 'Fox', 'Douglas', 'Western Gray', 'American Red', 'Eastern Chipmunk', 'Flying'],
    // Horse: ['Arabian', 'Thoroghbred', 'Paint', 'Morgan', 'Andalusian', 'Friesian', 'Palomino']
};

const filteredBreedItems = ref([])
const updateBreeds = () => {
    filteredBreedItems.value = breedOptions[petType.value] || []
}

watch(petType, (newPetType) => {
    if (newPetType) {
        updateBreeds()

    }
});
watch(breed, (newBreed) => {
    if (newBreed) {
        return newBreed;
    }
});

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

const fetchAllPetTypes = async () => {
    try {
        const response = await axios.post(`http://127.0.01:8000/api/auth/dynamic-pet/type/fetchAll/`, {},
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {

            petTypeItems.value = response.data.results;
            breedOptions.value = response.data.results.breeds;
        }
    } catch (error) {
        console.log(error);
    }
}

watch(petType, (newPetTypeId) => {
    if (newPetTypeId) {
        const selectedPet = petTypeItems.value.find(pet => pet.id === newPetTypeId);
        filteredBreedItems.value = selectedPet?.breeds || [];
    } else {
        filteredBreedItems.value = [];
    }
});

watch(fetchAllPetTypes)

//superadmin local data
userData.value = JSON.parse(localStorage.getItem('userData'));

const checkEdit = () => {
    if (props.userData != null) {
        isUpdate.value = true;
    }
}

checkEdit()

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

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isNewPetDrawerOpen', false);
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    });
}

const isAddNewUserDrawerVisible = ref(false);

const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('userData', {
                petName: petName.value,
                petType: petType.value,
                owner: owner.value,
                breed: breed.value,
                dateOfBirth: dateOfBirth.value,
                age: age.value,
                gender: gender.value,
                weight: weight.value,
                weightUnit: weightUnit.value,
                height: height.value,
                heightUnit: heightUnit.value,
                additionalInfo: additionalInfo.value,
                status: status.value,
            })

            if (!isUpdate.value) {
                await axios.post(`/api/auth/Customer/Pet/add/?pk=${props.customerData.id}`, {
                    petName: petName.value,
                    petType: petType.value,
                    owner: owner.value,
                    breed: breed.value,
                    dateOfBirth: dateOfBirth.value,
                    age: age.value,
                    gender: gender.value,
                    weight: weight.value,
                    weightUnit: weightUnit.value,
                    height: height.value,
                    heightUnit: heightUnit.value,
                    additionalInfo: additionalInfo.value,
                    status: status.value,
                },
                    {
                        headers: {
                            'Authorization': `Bearer ${accessToken}`,
                            'Content-Type': 'application/json'
                        }
                    }
                ).then((response) => {
                    if (response.status === 201) {
                        snacMsg.value = 'Pet added successfully.'
                        snackbarColor.value = 'success'
                        isUpdate.value = false
                        closeNavigationDrawer()
                        isAddNewUserDrawerVisible.value = true;
                        handleResponseSuccess(response)
                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e);
                })
            } else {
                await onUpdatePet()
            }
        }
    })
}

const onUpdatePet = async () => {
    try {
        const response = await axios.post(`/api/auth/Customer/pet/update/?id=${props.userData.id}`, {
            petName: petName.value,
            petType: petType.value,
            owner: owner.value,
            breed: breed.value,
            dateOfBirth: dateOfBirth.value,
            age: age.value,
            gender: gender.value,
            weight: weight.value,
            weightUnit: weightUnit.value,
            height: height.value,
            heightUnit: heightUnit.value,
            additionalInfo: additionalInfo.value,
            status: status.value,
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {
            snacMsg.value = 'Boarder details updated successfully.'
            // isSnackbarVisible.value = true
            snackbarColor.value = 'success'
            isUpdate.value = false
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isNewPetDrawerOpen', val)
}
</script>

<template>
    <section>
        <VDialog v-model="props.isNewPetDrawerOpen" max-width="600" max-height="500" persistent>
            <DialogCloseBtn @click="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: true }">
                <VCard flat class="search-header"
                    :title="props.customerData && props.customerData.fullName ? `Create Pet for ${props.customerData.fullName}` : 'Create Pet'">
                    <VCardText :style="`background: url(${AppSearchHeaderBg});`">
                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <!-- 👉 User -->
                                <VCol cols="6">
                                    <div v-if="props.customerData">
                                        <AppTextField v-model="owner" label="User" placeholder="User"
                                            :rules="[requiredValidator]" readonly :disabled="true" />
                                    </div>
                                    <div v-else>
                                        <!-- here wrtite for global after what? -->
                                    </div>
                                </VCol>

                                <!-- 👉 Name -->
                                <VCol cols="6">
                                    <AppTextField v-model="petName" :rules="[requiredValidator]" label="Pet Name"
                                        placeholder="Pet Name" />
                                </VCol>

                                <!-- 👉 Pet Type -->
                                <VCol cols="6">
                                    <AppSelect v-model="petType" label="Pet Type" placeholder="Pet Type"
                                        :rules="[requiredValidator]" @change="updateBreeds" :items="petTypeItems"
                                        item-title="name" item-value="id" />
                                </VCol>

                                <!-- 👉 Pet Breed -->
                                <VCol cols="6">
                                    <AppSelect v-model="breed" label="Breed" placeholder="Breed"
                                        :rules="[requiredValidator]" :items="filteredBreedItems" item-title="breed"
                                        item-value="id" />
                                </VCol>

                                <!-- 👉 Date Of Birth -->
                                <VCol cols="6">
                                    <AppDateTimePicker v-model="dateOfBirth" label="Date Of Birth"
                                        placeholder="Date of Birth" />
                                </VCol>

                                <!-- 👉 Age -->
                                <VCol cols="6">
                                    <AppTextField v-model="age" label="Age" placeholder="Age"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Gender -->
                                <VCol cols="12">
                                    <VRow no-gutters :rules="[requiredValidator]">
                                        <VCol cols="6" md="3" class="d-flex align-items-center">
                                            <label class="v-label" for="genderHorizontalIcons">Gender</label>
                                        </VCol>

                                        <VCol cols="12" md="9">
                                            <VRow>
                                                <VCol cols="4">
                                                    <VCheckbox v-model="gender" value="male" label="Male"
                                                        prepend-inner-icon="tabler-male" />
                                                </VCol>
                                                <VCol cols="4">
                                                    <VCheckbox v-model="gender" value="female" label="Female"
                                                        prepend-inner-icon="tabler-female" />
                                                </VCol>
                                                <VCol cols="4">
                                                    <VCheckbox v-model="gender" value="other" label="Other"
                                                        prepend-inner-icon="tabler-transgender" />
                                                </VCol>
                                            </VRow>
                                        </VCol>
                                    </VRow>
                                </VCol>

                                <!-- 👉 Weight -->
                                <VCol cols="6">
                                    <AppTextField v-model="weight" label="Weight" placeholder="Weight"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Weight Units -->
                                <VCol cols="6">
                                    <AppCombobox v-model="weightUnit" :items="weightUnitItems" label="Weight Unit"
                                        placeholder="Weight Units" :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Height -->
                                <VCol cols="6">
                                    <AppTextField v-model="height" label="Height" placeholder="Height"
                                        :rules="[requiredValidator]" />
                                </VCol>
                                <!-- 👉 Height Unit -->
                                <VCol cols="6">
                                    <AppCombobox v-model="heightUnit" :items="heightUnitItems" label="Height Unit"
                                        placeholder="Height Units" :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Additional Info -->
                                <VCol cols="12">
                                    <AppTextarea v-model="additionalInfo" label="Additional Info"
                                        placeholder="Additional Info" />
                                </VCol>

                                <!-- 👉 Status -->
                                <VCol cols="12">
                                    <VSwitch v-model="status" label="Status" />
                                </VCol>

                                <VSpacer />

                                <VCardText class="d-flex justify-end flex-wrap gap-3">
                                    <VBtn variant="tonal" color="secondary" @click="closeNavigationDrawer">
                                        Close
                                    </VBtn>
                                    <VBtn type="submit" class="me-3">
                                        {{ isUpdate ? 'Update' : 'Submit' }}
                                    </VBtn>
                                </VCardText>

                            </VRow>
                        </VForm>
                    </VCardText>
                </VCard>
            </PerfectScrollbar>
        </VDialog>

        <!-- <SelectBoardingCustomerDrawer v-if="isSelectBoardingCustomerDrawer"
            v-model:isDrawerOpen="isSelectBoardingCustomerDrawer" :userId="route.query.userId" /> -->

        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">

            <div>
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

<style lang="css">
.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}

.search-header {
    padding: 2rem !important;
    background-size: cover !important;
}

.search-header-input {
    border-radius: 0.25rem !important;
    border-radius: 0.375rem !important;
    background-color: rgb(var(--v-theme-surface));
    max-inline-size: 40.125rem !important;

    .v-field__prepend-inner {
        i {
            inset-block-start: 3px !important;

        }
    }
}

@media (max-width: 37.5rem) {
    .search-header {
        padding: 1.5rem !important;
    }
}
</style>
