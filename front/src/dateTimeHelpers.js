export const convertToReadableDate = (dateString) => {
  
    // Create a new Date object from the input string
    const date = new Date(dateString);
  
    // Define options for the format
    const options = {
      weekday: 'short', // E.g., 'Thu'
      year: 'numeric', // E.g., '2024'
      month: 'short', // E.g., 'Dec'
      day: 'numeric', // E.g., '19'
      hour: 'numeric', // E.g., '6'
      minute: 'numeric', // E.g., '36'
      hour12: true, // Use 12-hour clock (AM/PM)
    };
  
    // Format the date using Intl.DateTimeFormat
    const formattedDate = new Intl.DateTimeFormat('en-US', options).format(date);
  
    // Extract the time part separately to append 'pm' or 'am'
    const time = date.toLocaleString('en-US', {
      hour: 'numeric',
      minute: 'numeric',
      hour12: true,
    }).toLowerCase(); // Converts to "6:36 pm" or "6:36 am"
  
    // Return the final readable format
    return `${formattedDate.replace(',', '')} `;
  };


  export const formatUTCToLocalReadable = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString(); // Converts to readable local format
  }
  
  export const calculateDuration = (start, end) => {
    const startDate = new Date(start);
    const endDate = new Date(end);
    const diff = Math.abs(endDate - startDate); // in milliseconds
  
    const totalMinutes = Math.floor(diff / 1000 / 60);
    const hours = Math.floor(totalMinutes / 60);
    const minutes = totalMinutes % 60;
  
    const hourStr = hours > 0 ? `${hours} hour${hours !== 1 ? 's' : ''}` : "";
    const minuteStr = minutes > 0 ? `${minutes} minute${minutes !== 1 ? 's' : ''}` : "";

    if (hours === 0 && minutes === 0) return '0 hours'; // ⛔️ Skip if no duration
    if (hours === 0 && minutes != 0) return minuteStr; // ⛔️ Skip if no duration
    if (minutes === 0 && hours != 0) return hourStr; // ⛔️ Skip if no duration
    
  
    return [hourStr, minuteStr].filter(Boolean).join(" ");
  };
  

  // export const convertAndCalculateDuration = (start, end) => {
  //   const startDate = new Date(start);
  //   const endDate = new Date(end);
    
  //   // Convert both to readable local formats
  //   const formattedStart = startDate.toLocaleString();
  //   const formattedEnd = endDate.toLocaleString();
  
  //   // Calculate the duration
  //   const diff = Math.abs(endDate - startDate); // in ms
  //   const seconds = (diff / 1000).toFixed(3); // duration in seconds
  
  //   return {
  //     formattedStart,
  //     formattedEnd,
  //     duration: `${seconds} seconds`
  //   };
  // }
  

  