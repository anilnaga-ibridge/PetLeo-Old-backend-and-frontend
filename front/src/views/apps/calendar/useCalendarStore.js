import appConfig from "@/services/appConfig";
import axios from "@axios";

const isAddNewCalendarEventDrawerVisible = ref(false);

export const useCalendarStore = defineStore("calendar", {
  // arrow function recommended for full type inference
  state: () => ({
    availableCalendars: [],
    selectedCalendars: [],
  }),
  actions: {
    async fetchEvents() {
      // // Get token from storage
      // let accessToken;

      // if (appConfig.user_role != "superAdmin") {
      //   const rawToken = localStorage.getItem("accessToken");
      //   if (!rawToken) {
      //     throw new Error("No access token found");
      //   }

      //   // Parse token (handle cases where it's stored as JSON string)
      //   try {
      //     accessToken = JSON.parse(rawToken);
      //   } catch (e) {
      //     accessToken = rawToken; // If it's not JSON, use directly
      //   }
      // }

      const res = await axios.post(
        `/api/auth/ServiceProvider/calendar/bookings/fetchAll/`,
        {
          userId: appConfig.USER_ID,
          calendar: this.selectedCalendars,
          subuserId: appConfig.SUBUSER_ID,
        },
        // {
        //   headers: {
        //     // Authorization: `Bearer ${accessToken}`,
        //     "Content-Type": "application/json",
        //   },
        // }
      );
      console.log("ress", res);

      return res;
    },
    // async addNewCalendarEvent(event) {
    //   isAddNewCalendarEventDrawerVisible.value = true
    //   return event
    // },

    async addEvent(event) {
      return axios.post("/apps/calendar/events", { event });
    },
    async updateEvent(event) {
      return axios.post(`/apps/calendar/events/${event.id}`, { event });
    },
    async removeEvent(eventId) {
      return axios.delete(`/apps/calendar/events/${eventId}`);
    },
  },
});
